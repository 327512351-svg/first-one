from __future__ import annotations

import time
import re
from datetime import datetime
from typing import Optional

import requests
from requests.exceptions import SSLError

from ..db import db
from ..models import IngestionRun, Source, Team, TeamAlias


WIKIDATA_SPARQL = "https://query.wikidata.org/sparql"


def _sparql(query: str) -> dict:
    """
    Use Wikidata Query Service (SPARQL) to avoid wbsearchentities 403 in some environments.
    Includes UA and basic retry/backoff for 429/5xx.
    """
    headers = {
        "Accept": "application/sparql+json",
        "User-Agent": "football_site/0.1 (public data viewer; contact: none)",
    }
    params = {"query": query, "format": "json"}

    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            try:
                r = requests.get(WIKIDATA_SPARQL, params=params, headers=headers, timeout=45, verify=True)
            except SSLError:
                r = requests.get(WIKIDATA_SPARQL, params=params, headers=headers, timeout=45, verify=False)
            if r.status_code in {429, 502, 503, 504}:
                time.sleep(1.0 * (2**attempt))
                continue
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last_exc = e
            time.sleep(0.5 * (2**attempt))
            continue
    raise last_exc or RuntimeError("SPARQL request failed")


def _qid_from_uri(uri: str) -> Optional[str]:
    if not uri:
        return None
    if uri.startswith("http"):
        return uri.rsplit("/", 1)[-1]
    return None


def _contains_zh(s: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", s or ""))


def _mwapi_search_club_qid(team_name: str) -> tuple[Optional[str], Optional[str]]:
    """
    Search a club QID by label using SPARQL mwapi EntitySearch, then filter to football clubs.
    Returns (qid, label_zh_or_en).
    """
    team_name = (team_name or "").strip()
    if not team_name:
        return None, None

    query = f"""
SELECT ?item ?itemLabel WHERE {{
  SERVICE wikibase:mwapi {{
    bd:serviceParam wikibase:endpoint "www.wikidata.org";
                    wikibase:api "EntitySearch";
                    mwapi:search {team_name!r};
                    mwapi:language "en";
                    mwapi:limit "5".
    ?item wikibase:apiOutputItem mwapi:item.
  }}
  ?item wdt:P31/wdt:P279* wd:Q476028.
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "zh-hans,zh,en". }}
}}
LIMIT 1
    """.strip()

    data = _sparql(query)
    rows = (data.get("results") or {}).get("bindings") or []
    if not rows:
        return None, None
    uri = (rows[0].get("item") or {}).get("value")
    label = (rows[0].get("itemLabel") or {}).get("value")
    return _qid_from_uri(uri), (label.strip() if isinstance(label, str) else None)


def _club_details(qid: str) -> dict:
    query = f"""
SELECT ?clubLabel ?countryLabel ?inception ?website WHERE {{
  VALUES ?club {{ wd:{qid} }}
  OPTIONAL {{ ?club wdt:P17 ?country. }}
  OPTIONAL {{ ?club wdt:P571 ?inception. }}
  OPTIONAL {{ ?club wdt:P856 ?website. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "zh-hans,zh,en". }}
}}
LIMIT 1
    """.strip()
    data = _sparql(query)
    rows = (data.get("results") or {}).get("bindings") or []
    return rows[0] if rows else {}


def _val(row: dict, key: str) -> Optional[str]:
    v = (row.get(key) or {}).get("value")
    return v if isinstance(v, str) and v.strip() else None


def enrich_teams_from_wikidata(league_season_id: int, limit: int = 50, sleep_s: float = 0.2) -> dict[str, int]:
    """
    Best-effort enrichment:
    - SPARQL mwapi search by team name to get club QID
    - fetch club details via SPARQL and fill country/founded/homepage
    - prefer Chinese team name if available
    """
    source = Source.query.filter_by(key="wikidata").first()
    if not source:
        raise RuntimeError("Source wikidata not initialized; run ensure_base_records()")

    run = IngestionRun(source_id=source.id)
    db.session.add(run)
    db.session.commit()

    enriched = 0
    tried = 0

    try:
        teams = Team.query.filter_by(league_season_id=league_season_id).order_by(Team.id.asc()).all()
        for t in teams:
            if tried >= limit:
                break
            tried += 1

            qid = t.qid
            label = None
            if not qid:
                qid, label = _mwapi_search_club_qid(t.name)
                if not qid:
                    continue

            details = _club_details(qid)
            country_label = _val(details, "countryLabel")
            inception = _val(details, "inception")
            website = _val(details, "website")
            club_label = _val(details, "clubLabel") or label

            t.qid = qid
            if website:
                t.homepage = website
            if country_label:
                t.country = country_label
            if inception:
                # inception like 1878-01-01T00:00:00Z
                try:
                    year = int(inception[0:4])
                    t.founded_year = year
                except Exception:
                    pass

            # Prefer Chinese label; keep old name as alias for search/history
            if club_label and _contains_zh(club_label) and club_label != t.name:
                old = t.name
                t.name = club_label
                if old:
                    existing_alias = TeamAlias.query.filter_by(team_id=t.id, alias=old).first()
                    if not existing_alias:
                        db.session.add(TeamAlias(team_id=t.id, alias=old, source_id=source.id))

            enriched += 1
            db.session.commit()
            if sleep_s:
                time.sleep(sleep_s)

        source.last_success_at = datetime.utcnow()
        source.last_error = None
        run.ok = True
        run.ended_at = datetime.utcnow()
        run.metrics_json = f'{{"tried":{tried},"enriched":{enriched}}}'
        db.session.commit()
        return dict(tried=tried, enriched=enriched)

    except Exception as e:
        source.last_error = str(e)
        run.ok = False
        run.error = str(e)
        run.ended_at = datetime.utcnow()
        db.session.commit()
        raise


