from __future__ import annotations

from ..db import db
from ..models import League, LeagueSeason, Source


LEAGUES = [
    ("EPL", "英格兰超级联赛", "England"),
    ("LIGA", "西班牙甲级联赛", "Spain"),
    ("SERIEA", "意大利甲级联赛", "Italy"),
    ("BUNDES", "德国甲级联赛", "Germany"),
    ("L1", "法国甲级联赛", "France"),
]


def ensure_base_records() -> dict[str, int]:
    """
    Create canonical leagues and sources (idempotent).
    Returns dict of source_key -> source_id
    """
    sources = [
        dict(
            key="football_data_uk",
            name="football-data.co.uk (CSV)",
            kind="csv",
            base_url="https://www.football-data.co.uk/",
            license_hint="Public/free access; please review terms on the site.",
        ),
        dict(
            key="wikidata",
            name="Wikidata",
            kind="api",
            base_url="https://www.wikidata.org/",
            license_hint="CC0 (Wikidata statements); see Wikidata licensing.",
        ),
        dict(
            key="manual",
            name="Manual Import (CSV)",
            kind="csv",
            base_url="",
            license_hint="User provided.",
        ),
    ]

    source_ids: dict[str, int] = {}
    for s in sources:
        existing = Source.query.filter_by(key=s["key"]).first()
        if not existing:
            existing = Source(**s)
            db.session.add(existing)
            db.session.commit()
        source_ids[s["key"]] = existing.id

    for code, name, country in LEAGUES:
        l = League.query.filter_by(code=code).first()
        if not l:
            db.session.add(League(code=code, name=name, country=country))
            db.session.commit()

    return source_ids


def ensure_league_season(code: str, season: str, source_id: int) -> LeagueSeason:
    league = League.query.filter_by(code=code).first()
    if not league:
        raise ValueError(f"Unknown league code: {code}")

    ls = LeagueSeason.query.filter_by(league_id=league.id, season=season).first()
    if not ls:
        ls = LeagueSeason(league_id=league.id, season=season, source_id=source_id)
        db.session.add(ls)
        db.session.commit()
    else:
        if source_id and ls.source_id != source_id:
            ls.source_id = source_id
            db.session.commit()
    return ls


