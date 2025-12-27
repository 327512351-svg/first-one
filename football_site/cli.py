from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .app import create_app
from .db import db
from .ingest.bootstrap import ensure_base_records, ensure_league_season
from .ingest.football_data_uk import FD_DIV_BY_LEAGUE, ingest_football_data_uk
from .ingest.wikidata import enrich_teams_from_wikidata
from .ingest.wikidata_players import ingest_players_for_league_season
from .ingest.id_map import apply_team_qid_map, load_team_qid_map, suggest_team_keys
from .models import League, LeagueSeason
from .schema_upgrade import ensure_schema_upgrades


def cmd_init_db(_args) -> int:
    app = create_app()
    with app.app_context():
        db.create_all()
        ensure_schema_upgrades()
        ensure_base_records()
    print("完成：数据库已初始化")
    return 0


def cmd_run(args) -> int:
    app = create_app()
    host = args.host
    port = args.port
    app.run(debug=args.debug, host=host, port=port)
    return 0


def cmd_ingest_all(args) -> int:
    app = create_app()
    with app.app_context():
        ensure_schema_upgrades()
        ensure_base_records()

        season = args.season
        for league_code in ["EPL", "LIGA", "SERIEA", "BUNDES", "L1"]:
            print(f"[football-data.co.uk] ingest {league_code} {season} ...")
            ingest_football_data_uk(league_code=league_code, season=season, sleep_s=args.sleep)

        # Wikidata enrichment / players (optional)
        if args.wikidata or args.wikidata_players:
            for league_code in ["EPL", "LIGA", "SERIEA", "BUNDES", "L1"]:
                ls = _get_league_season(league_code, season)
                if not ls:
                    continue
                if args.wikidata:
                    print(f"[wikidata] enrich teams {league_code} {season} ...")
                    enrich_teams_from_wikidata(league_season_id=ls.id, limit=args.wikidata_limit, sleep_s=args.sleep)
                if args.wikidata_players:
                    print(f"[wikidata] 导入球员 {league_code} {season} ...")
                    ingest_players_for_league_season(
                        league_season_id=ls.id,
                        per_team_limit=args.player_per_team_limit,
                        sleep_s=args.sleep,
                    )

    print("完成：数据导入已结束")
    return 0


def cmd_team_map(args) -> int:
    app = create_app()
    with app.app_context():
        ensure_base_records()
        ls = _get_league_season(args.league, args.season)
        if not ls:
            raise SystemExit(f"LeagueSeason not found: {args.league} {args.season}. Run ingest first.")

        if args.print_keys:
            for k in suggest_team_keys(ls.id):
                print(k)
            return 0

        mapping = load_team_qid_map(args.map_file)
        season_map = mapping.get(args.season) or {}
        league_map = season_map.get(args.league.upper()) or {}
        metrics = apply_team_qid_map(ls.id, league_map)
        print(f"完成：已应用映射 {metrics}")
        return 0


def _get_league_season(league_code: str, season: str) -> LeagueSeason | None:
    league = League.query.filter_by(code=league_code).first()
    if not league:
        return None
    return LeagueSeason.query.filter_by(league_id=league.id, season=season).first()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="football_site")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init-db", help="Create tables and base records")
    p_init.set_defaults(func=cmd_init_db)

    p_run = sub.add_parser("run", help="Run web server")
    p_run.add_argument("--host", default="127.0.0.1")
    p_run.add_argument("--port", default=5005, type=int)
    p_run.add_argument("--debug", default=True, action=argparse.BooleanOptionalAction)
    p_run.set_defaults(func=cmd_run)

    p_ing = sub.add_parser("ingest-all", help="Ingest public data sources")
    p_ing.add_argument("--season", default="2526", help="Europe season code like 2526")
    p_ing.add_argument("--sleep", default=0.0, type=float, help="Sleep seconds between requests (politeness)")
    p_ing.add_argument("--wikidata", default=False, action="store_true", help="Enrich teams via Wikidata")
    p_ing.add_argument("--wikidata-limit", default=200, type=int, help="Max teams to enrich per league season")
    p_ing.add_argument("--wikidata-players", default=False, action="store_true", help="Also ingest players via Wikidata (best-effort)")
    p_ing.add_argument("--player-per-team-limit", default=35, type=int, help="Max players per team from Wikidata")
    p_ing.set_defaults(func=cmd_ingest_all)

    p_map = sub.add_parser("team-map", help="Print/apply team normalized_name -> Wikidata QID mapping")
    p_map.add_argument("--league", required=True, help="League code, e.g. EPL")
    p_map.add_argument("--season", required=True, help="Season code, e.g. 2526")
    p_map.add_argument("--map-file", default=str(Path(__file__).parent / "data" / "mappings" / "team_qids.json"))
    p_map.add_argument("--print-keys", default=False, action="store_true", help="Print normalized team keys")
    p_map.set_defaults(func=cmd_team_map)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))


