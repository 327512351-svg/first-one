from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from ..db import db
from ..models import Source, Team, TeamAlias
from ..web.utils import norm_name


def load_team_qid_map(path: str) -> dict:
    """
    File format (example):

    {
      "2526": {
        "EPL": {
          "arsenal": "Q9617",
          "manchester city": "Q50602"
        }
      }
    }

    Keys under each league are normalized team names (lowercase, single spaces).
    """
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def apply_team_qid_map(league_season_id: int, mapping_for_league: dict[str, str]) -> dict[str, int]:
    """
    Apply a normalized_name -> QID mapping onto teams of a league season.
    Also stores the mapping in fs_team_aliases for traceability.
    """
    source = Source.query.filter_by(key="manual").first()
    if not source:
        raise RuntimeError("Source manual not initialized; run ensure_base_records()")

    updated = 0
    missing = 0
    for t in Team.query.filter_by(league_season_id=league_season_id).all():
        qid = mapping_for_league.get(t.normalized_name)
        if not qid:
            missing += 1
            continue
        if t.qid != qid:
            t.qid = qid
            updated += 1
        _ensure_alias(t, t.name, source.id)
    db.session.commit()
    return dict(updated=updated, missing=missing)


def _ensure_alias(team: Team, alias: str, source_id: int):
    alias = (alias or "").strip()
    if not alias:
        return
    existing = TeamAlias.query.filter_by(team_id=team.id, alias=alias).first()
    if existing:
        return
    db.session.add(TeamAlias(team_id=team.id, alias=alias, source_id=source_id))


def suggest_team_keys(league_season_id: int) -> list[str]:
    """
    Convenience: return normalized names to help users build the mapping file.
    """
    return sorted({t.normalized_name for t in Team.query.filter_by(league_season_id=league_season_id).all()})


