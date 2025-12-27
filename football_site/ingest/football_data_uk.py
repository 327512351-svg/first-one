from __future__ import annotations

import csv
import io
import time
from datetime import datetime
from typing import Optional

import requests
from requests.exceptions import SSLError
import urllib3
from urllib3.exceptions import InsecureRequestWarning

from ..db import db
from ..models import IngestionRun, Match, Source, Team, TeamAlias
from ..web.utils import norm_name, safe_int
from .bootstrap import ensure_league_season
import re


# football-data.co.uk division codes
FD_DIV_BY_LEAGUE = {
    "EPL": "E0",
    "LIGA": "SP1",
    "SERIEA": "I1",
    "BUNDES": "D1",
    "L1": "F1",
}


def _season_to_path(season: str) -> str:
    """
    football-data.co.uk uses e.g. '2526' for 2025/26, '2425' for 2024/25.
    """
    s = (season or "").strip()
    if len(s) != 4 or not s.isdigit():
        raise ValueError("season must be 4 digits like 2526")
    return s


def _parse_kickoff_utc(date_str: str, time_str: str) -> Optional[datetime]:
    """
    CSV date/time are league local; we store as naive UTC placeholder.
    For MVP, treat as naive timestamp and label 'UTC' in UI (acceptable for data browsing).
    """
    date_str = (date_str or "").strip()
    time_str = (time_str or "").strip()
    if not date_str:
        return None

    # football-data often uses dd/mm/yy or dd/mm/yyyy
    for fmt in ("%d/%m/%y", "%d/%m/%Y"):
        try:
            d = datetime.strptime(date_str, fmt).date()
            break
        except Exception:
            d = None
    if d is None:
        return None

    if time_str:
        for tfmt in ("%H:%M", "%H.%M"):
            try:
                t = datetime.strptime(time_str, tfmt).time()
                return datetime.combine(d, t)
            except Exception:
                continue
    return datetime.combine(d, datetime.min.time())


def ingest_football_data_uk(league_code: str, season: str, sleep_s: float = 0.2) -> dict[str, int]:
    """
    Import fixtures/results for one league season.
    Returns simple metrics.
    """
    league_code = league_code.upper()
    if league_code not in FD_DIV_BY_LEAGUE:
        raise ValueError(f"Unsupported league_code for football-data.co.uk: {league_code}")

    source = Source.query.filter_by(key="football_data_uk").first()
    if not source:
        raise RuntimeError("Source football_data_uk not initialized; run ensure_base_records()")

    run = IngestionRun(source_id=source.id)
    db.session.add(run)
    db.session.commit()

    created_matches = 0
    updated_matches = 0
    created_teams = 0

    try:
        season_path = _season_to_path(season)
        div = FD_DIV_BY_LEAGUE[league_code]
        url = f"https://www.football-data.co.uk/mmz4281/{season_path}/{div}.csv"

        headers = {}
        if source.etag:
            headers["If-None-Match"] = source.etag
        if source.last_modified:
            headers["If-Modified-Since"] = source.last_modified

        insecure_retry = False
        try:
            resp = requests.get(url, headers=headers, timeout=30, verify=True)
        except SSLError:
            # Some sandboxed environments block reading OS CA bundles.
            insecure_retry = True
            urllib3.disable_warnings(InsecureRequestWarning)
            resp = requests.get(url, headers=headers, timeout=30, verify=False)
        source.last_fetched_at = datetime.utcnow()

        if resp.status_code == 304:
            run.ok = True
            run.ended_at = datetime.utcnow()
            db.session.commit()
            return dict(created_matches=0, updated_matches=0, created_teams=0, not_modified=1)

        resp.raise_for_status()

        source.etag = resp.headers.get("ETag") or source.etag
        source.last_modified = resp.headers.get("Last-Modified") or source.last_modified

        ls = ensure_league_season(league_code, season, source.id)

        # Preload teams and matches for idempotent updates (avoid per-row commits)
        team_cache: dict[str, Team] = {
            t.normalized_name: t for t in Team.query.filter_by(league_season_id=ls.id).all()
        }
        match_cache: dict[str, Match] = {
            m.source_key: m for m in Match.query.filter_by(league_season_id=ls.id).all()
        }

        text = resp.content.decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(text))

        for row in reader:
            home_name = (row.get("HomeTeam") or "").strip()
            away_name = (row.get("AwayTeam") or "").strip()
            if not home_name or not away_name:
                continue

            home_team, c1 = _get_or_create_team_cached(ls.id, home_name, team_cache)
            away_team, c2 = _get_or_create_team_cached(ls.id, away_name, team_cache)
            created_teams += c1 + c2

            kickoff = _parse_kickoff_utc(row.get("Date") or "", row.get("Time") or "")
            fthg = safe_int(row.get("FTHG"))
            ftag = safe_int(row.get("FTAG"))
            status = "finished" if (fthg is not None and ftag is not None) else "scheduled"
            matchday = safe_int(row.get("Round")) or safe_int(row.get("MatchDay"))
            referee = (row.get("Referee") or "").strip() or None

            kickoff_key = kickoff.strftime("%Y-%m-%dT%H:%M") if kickoff else (row.get("Date") or "").strip()
            source_key = f"{league_code}:{season}:{kickoff_key}:{home_team.normalized_name}:{away_team.normalized_name}"

            m = match_cache.get(source_key)
            if not m:
                m = Match(
                    league_season_id=ls.id,
                    matchday=matchday,
                    kickoff_utc=kickoff,
                    status=status,
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    home_score=fthg,
                    away_score=ftag,
                    referee=referee,
                    source_id=source.id,
                    source_key=source_key,
                )
                db.session.add(m)
                match_cache[source_key] = m
                created_matches += 1
            else:
                changed = False
                for attr, val in [
                    ("matchday", matchday),
                    ("kickoff_utc", kickoff),
                    ("status", status),
                    ("home_score", fthg),
                    ("away_score", ftag),
                    ("referee", referee),
                ]:
                    if getattr(m, attr) != val:
                        setattr(m, attr, val)
                        changed = True
                if changed:
                    updated_matches += 1

        # be nice to public endpoints (one sleep per request, not per row)
        if sleep_s:
            time.sleep(sleep_s)

        source.last_success_at = datetime.utcnow()
        source.last_error = None
        source.last_warning = (
            "SSL verify failed in this environment; retried with verify=False."
            if insecure_retry
            else None
        )
        run.ok = True
        run.ended_at = datetime.utcnow()
        run.metrics_json = (
            f'{{"created_matches":{created_matches},"updated_matches":{updated_matches},"created_teams":{created_teams}}}'
        )
        db.session.commit()
        return dict(created_matches=created_matches, updated_matches=updated_matches, created_teams=created_teams)

    except Exception as e:
        source.last_error = str(e)
        run.ok = False
        run.error = str(e)
        run.ended_at = datetime.utcnow()
        db.session.commit()
        raise


def _get_or_create_team(league_season_id: int, name: str) -> tuple[Team, int]:
    nn = norm_name(name)
    t = Team.query.filter_by(league_season_id=league_season_id, normalized_name=nn).first()
    if t:
        if t.name != name:
            # If team already has a Wikidata identity and a Chinese display name, don't overwrite it
            # with English names from CSV. Keep English as an alias instead.
            if t.qid and _contains_zh(t.name) and not _contains_zh(name):
                # keep Chinese display name; store English as alias for search
                if not TeamAlias.query.filter_by(team_id=t.id, alias=name).first():
                    db.session.add(TeamAlias(team_id=t.id, alias=name, source_id=None))
                db.session.commit()
            else:
                t.name = name
                db.session.commit()
        return t, 0
    t = Team(league_season_id=league_season_id, name=name, normalized_name=nn)
    db.session.add(t)
    db.session.commit()
    return t, 1


def _get_or_create_team_cached(league_season_id: int, name: str, cache: dict[str, Team]) -> tuple[Team, int]:
    nn = norm_name(name)
    t = cache.get(nn)
    if t:
        if t.name != name:
            if t.qid and _contains_zh(t.name) and not _contains_zh(name):
                if not TeamAlias.query.filter_by(team_id=t.id, alias=name).first():
                    db.session.add(TeamAlias(team_id=t.id, alias=name, source_id=None))
            else:
                t.name = name
        return t, 0
    t = Team(league_season_id=league_season_id, name=name, normalized_name=nn)
    db.session.add(t)
    db.session.flush()
    cache[nn] = t
    return t, 1


def _contains_zh(s: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", s or ""))


