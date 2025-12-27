from __future__ import annotations

import time
from datetime import datetime
from typing import Optional

import requests
from requests.exceptions import SSLError

from ..db import db
from ..models import IngestionRun, Player, Source, Team
from ..web.utils import norm_name


WIKIDATA_SPARQL = "https://query.wikidata.org/sparql"


def _sparql(query: str) -> dict:
    """
    SPARQL endpoint requires a User-Agent; some environments require verify=False.
    """
    headers = {
        "Accept": "application/sparql+json",
        "User-Agent": "football_site/0.1 (public data viewer; contact: none)",
    }
    params = {"query": query, "format": "json"}
    try:
        r = requests.get(WIKIDATA_SPARQL, params=params, headers=headers, timeout=45, verify=True)
    except SSLError:
        r = requests.get(WIKIDATA_SPARQL, params=params, headers=headers, timeout=45, verify=False)
    r.raise_for_status()
    return r.json()


def _qid_from_uri(uri: str) -> Optional[str]:
    if not uri:
        return None
    if uri.startswith("http"):
        return uri.rsplit("/", 1)[-1]
    return None


def ingest_players_for_league_season(
    league_season_id: int,
    per_team_limit: int = 35,
    sleep_s: float = 0.2,
) -> dict[str, int]:
    """
    Best-effort: for each team (with qid) in a league season, query 'current club' players.
    Stores Chinese labels when available.
    """
    source = Source.query.filter_by(key="wikidata").first()
    if not source:
        raise RuntimeError("Source wikidata not initialized; run ensure_base_records()")

    run = IngestionRun(source_id=source.id)
    db.session.add(run)
    db.session.commit()

    deleted_before = Player.query.filter_by(league_season_id=league_season_id).count()
    Player.query.filter_by(league_season_id=league_season_id).delete(synchronize_session=False)
    db.session.commit()

    created = 0
    updated = 0
    teams_used = 0
    seen_qids: set[str] = set()

    try:
        teams = Team.query.filter_by(league_season_id=league_season_id).order_by(Team.id.asc()).all()
        for t in teams:
            if not t.qid:
                continue
            teams_used += 1

            # PreferredRank usually represents the current club for players with curated data.
            query = f"""
PREFIX wikibase: <http://wikiba.se/ontology#>
SELECT ?player ?playerLabel ?birth ?nationalityLabel ?positionLabel WHERE {{
  ?player wdt:P31 wd:Q5.
  ?player wdt:P106 wd:Q937857.
  ?player p:P54 ?clubStmt.
  ?clubStmt ps:P54 wd:{t.qid}.
  ?clubStmt wikibase:rank wikibase:PreferredRank.
  OPTIONAL {{ ?player wdt:P569 ?birth. }}
  OPTIONAL {{ ?player wdt:P27 ?nationality. }}
  OPTIONAL {{ ?player wdt:P413 ?position. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "zh-hans,zh,en". }}
}}
LIMIT {int(per_team_limit)}
            """.strip()

            data = _sparql(query)
            rows = (data.get("results") or {}).get("bindings") or []

            # Fallback: current club statements without end time (data quality varies).
            # Use it to top up the squad if PreferredRank returns too few.
            if len(rows) < int(per_team_limit):
                query2 = f"""
SELECT ?player ?playerLabel ?birth ?nationalityLabel ?positionLabel WHERE {{
  ?player wdt:P31 wd:Q5.
  ?player wdt:P106 wd:Q937857.
  ?player p:P54 ?clubStmt.
  ?clubStmt ps:P54 wd:{t.qid}.
  FILTER NOT EXISTS {{ ?clubStmt pq:P582 ?endTime. }}
  OPTIONAL {{ ?player wdt:P569 ?birth. }}
  OPTIONAL {{ ?player wdt:P27 ?nationality. }}
  OPTIONAL {{ ?player wdt:P413 ?position. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "zh-hans,zh,en". }}
}}
LIMIT {int(per_team_limit) * 3}
                """.strip()
                data2 = _sparql(query2)
                rows2 = (data2.get("results") or {}).get("bindings") or []
                rows = rows + rows2

            added_for_team = 0
            for row in rows:
                player_uri = (row.get("player") or {}).get("value")
                qid = _qid_from_uri(player_uri)
                name = ((row.get("playerLabel") or {}).get("value") or "").strip()
                if not qid or not name:
                    continue
                if qid in seen_qids:
                    continue
                seen_qids.add(qid)

                birth_raw = (row.get("birth") or {}).get("value")
                birth_date = _parse_birth_date(birth_raw)
                nationality = ((row.get("nationalityLabel") or {}).get("value") or "").strip() or None
                position = ((row.get("positionLabel") or {}).get("value") or "").strip() or None

                p = Player(
                    league_season_id=league_season_id,
                    name=name,
                    normalized_name=norm_name(name),
                    birth_date=birth_date,
                    nationality=nationality,
                    position=position,
                    current_team_id=t.id,
                    qid=qid,
                )
                db.session.add(p)
                created += 1
                added_for_team += 1
                if added_for_team >= int(per_team_limit):
                    break

            db.session.commit()
            if sleep_s:
                time.sleep(sleep_s)

        source.last_success_at = datetime.utcnow()
        source.last_error = None
        run.ok = True
        run.ended_at = datetime.utcnow()
        run.metrics_json = f'{{"teams_used":{teams_used},"deleted_before":{deleted_before},"created":{created}}}'
        db.session.commit()
        return dict(teams_used=teams_used, deleted_before=deleted_before, created=created)

    except Exception as e:
        source.last_error = str(e)
        run.ok = False
        run.error = str(e)
        run.ended_at = datetime.utcnow()
        db.session.commit()
        raise


def _parse_birth_date(birth_raw: Optional[str]):
    if not birth_raw:
        return None
    # values often look like '1990-01-01T00:00:00Z' or '1990-01-01'
    try:
        s = birth_raw.split("T", 1)[0]
        return datetime.strptime(s, "%Y-%m-%d").date()
    except Exception:
        return None


