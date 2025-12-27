from __future__ import annotations

from datetime import datetime

from flask import Blueprint, abort, make_response, redirect, render_template, request, url_for
from sqlalchemy import or_

from ..db import db
from ..models import (
    CorrectionSubmission,
    Favorite,
    IngestionRun,
    League,
    LeagueSeason,
    Match,
    Player,
    Source,
    Team,
    TeamAlias,
)
from .utils import ensure_client_id, json_dumps, norm_name

football_bp = Blueprint("football", __name__, template_folder="templates", static_folder="static")


def _with_client_cookie(resp):
    client_id = ensure_client_id()
    resp.set_cookie("fs_client_id", client_id, max_age=60 * 60 * 24 * 365 * 3, httponly=True, samesite="Lax")
    return resp


def _current_season_default() -> str:
    # Europe current season likely "2526" at Dec 2025; keep configurable via query string / ingest.
    return request.args.get("season") or "2526"


@football_bp.get("/")
def home():
    season = _current_season_default()
    leagues = League.query.filter(League.code != "CSL").order_by(League.name.asc()).all()
    sources = Source.query.order_by(Source.name.asc()).all()

    today = datetime.utcnow().date()
    today_matches = (
        Match.query.join(LeagueSeason)
        .filter(LeagueSeason.season == season)
        .filter(Match.kickoff_utc.isnot(None))
        .filter(db.func.date(Match.kickoff_utc) == today)
        .order_by(Match.kickoff_utc.asc())
        .limit(50)
        .all()
    )

    resp = make_response(
        render_template(
            "football/home.html",
            season=season,
            leagues=leagues,
            sources=sources,
            today_matches=today_matches,
        )
    )
    return _with_client_cookie(resp)


@football_bp.get("/leagues")
def leagues():
    season = _current_season_default()
    leagues = League.query.filter(League.code != "CSL").order_by(League.name.asc()).all()
    return _with_client_cookie(make_response(render_template("football/leagues.html", season=season, leagues=leagues)))


@football_bp.get("/league/<code>")
def league_view(code: str):
    season = _current_season_default()
    league = League.query.filter_by(code=code.upper()).first_or_404()
    ls = LeagueSeason.query.filter_by(league_id=league.id, season=season).first()
    matches = []
    standings = []
    if ls:
        matches = (
            Match.query.filter_by(league_season_id=ls.id)
            .order_by(Match.kickoff_utc.asc().nulls_last(), Match.id.asc())
            .all()
        )
        standings = _compute_standings(ls.id)

    resp = make_response(
        render_template(
            "football/league.html",
            season=season,
            league=league,
            league_season=ls,
            matches=matches,
            standings=standings,
        )
    )
    return _with_client_cookie(resp)


def _compute_standings(league_season_id: int):
    teams = Team.query.filter_by(league_season_id=league_season_id).all()
    by_id = {
        t.id: dict(
            team=t,
            played=0,
            wins=0,
            draws=0,
            losses=0,
            gf=0,
            ga=0,
            gd=0,
            pts=0,
        )
        for t in teams
    }

    finished = Match.query.filter_by(league_season_id=league_season_id, status="finished").all()
    for m in finished:
        if m.home_score is None or m.away_score is None:
            continue
        h = by_id.get(m.home_team_id)
        a = by_id.get(m.away_team_id)
        if not h or not a:
            continue
        h["played"] += 1
        a["played"] += 1
        h["gf"] += m.home_score
        h["ga"] += m.away_score
        a["gf"] += m.away_score
        a["ga"] += m.home_score

        if m.home_score > m.away_score:
            h["wins"] += 1
            a["losses"] += 1
            h["pts"] += 3
        elif m.home_score < m.away_score:
            a["wins"] += 1
            h["losses"] += 1
            a["pts"] += 3
        else:
            h["draws"] += 1
            a["draws"] += 1
            h["pts"] += 1
            a["pts"] += 1

    for row in by_id.values():
        row["gd"] = row["gf"] - row["ga"]

    rows = list(by_id.values())
    rows.sort(key=lambda r: (r["pts"], r["gd"], r["gf"]), reverse=True)
    return rows


@football_bp.get("/match/<int:match_id>")
def match_view(match_id: int):
    m = Match.query.get_or_404(match_id)
    resp = make_response(render_template("football/match.html", match=m))
    return _with_client_cookie(resp)


@football_bp.get("/team/<int:team_id>")
def team_view(team_id: int):
    t = Team.query.get_or_404(team_id)
    matches = (
        Match.query.filter_by(league_season_id=t.league_season_id)
        .filter((Match.home_team_id == t.id) | (Match.away_team_id == t.id))
        .order_by(Match.kickoff_utc.asc().nulls_last(), Match.id.asc())
        .all()
    )
    players = (
        Player.query.filter_by(league_season_id=t.league_season_id, current_team_id=t.id)
        .order_by(Player.name.asc())
        .limit(200)
        .all()
    )
    resp = make_response(render_template("football/team.html", team=t, matches=matches, players=players))
    return _with_client_cookie(resp)


@football_bp.get("/search")
def search():
    q = (request.args.get("q") or "").strip()
    season = _current_season_default()

    teams = []
    players = []
    if q:
        q_like = f"%{q}%"
        nq = f"%{norm_name(q)}%"
        teams = (
            Team.query.join(LeagueSeason)
            .outerjoin(TeamAlias, TeamAlias.team_id == Team.id)
            .filter(LeagueSeason.season == season)
            .filter(or_(Team.name.like(q_like), TeamAlias.alias.like(q_like), Team.normalized_name.like(nq)))
            .distinct()
            .order_by(Team.name.asc())
            .limit(50)
            .all()
        )
        players = (
            Player.query.join(LeagueSeason)
            .filter(LeagueSeason.season == season)
            .filter(or_(Player.name.like(q_like), Player.normalized_name.like(nq)))
            .order_by(Player.name.asc())
            .limit(50)
            .all()
        )

    resp = make_response(render_template("football/search.html", q=q, season=season, teams=teams, players=players))
    return _with_client_cookie(resp)


@football_bp.get("/player/<int:player_id>")
def player_view(player_id: int):
    p = Player.query.get_or_404(player_id)
    resp = make_response(render_template("football/player.html", player=p))
    return _with_client_cookie(resp)


@football_bp.get("/favorites")
def favorites():
    client_id = ensure_client_id()
    favs = Favorite.query.filter_by(client_id=client_id, kind="team").order_by(Favorite.created_at.desc()).all()
    team_ids = [f.entity_id for f in favs]
    teams = Team.query.filter(Team.id.in_(team_ids)).all() if team_ids else []
    teams_by_id = {t.id: t for t in teams}
    ordered = [teams_by_id.get(tid) for tid in team_ids if tid in teams_by_id]
    resp = make_response(render_template("football/favorites.html", teams=ordered))
    return _with_client_cookie(resp)


@football_bp.get("/about")
def about():
    sources = Source.query.order_by(Source.name.asc()).all()
    resp = make_response(render_template("football/about.html", sources=sources))
    return _with_client_cookie(resp)


@football_bp.get("/admin/ingestion")
def admin_ingestion():
    runs = IngestionRun.query.order_by(IngestionRun.started_at.desc()).limit(50).all()
    sources = Source.query.order_by(Source.name.asc()).all()
    resp = make_response(render_template("football/admin_ingestion.html", runs=runs, sources=sources))
    return _with_client_cookie(resp)


@football_bp.post("/correction")
def submit_correction():
    client_id = ensure_client_id()
    entity_kind = (request.form.get("entity_kind") or "").strip()
    entity_id = request.form.get("entity_id")
    message = (request.form.get("message") or "").strip()

    if entity_kind not in {"league", "match", "team", "player"}:
        abort(400)

    try:
        eid = int(entity_id) if entity_id else None
    except Exception:
        eid = None

    if not message:
        abort(400)

    db.session.add(
        CorrectionSubmission(
            client_id=client_id,
            entity_kind=entity_kind,
            entity_id=eid,
            payload_json=json_dumps({"message": message}),
        )
    )
    db.session.commit()

    next_url = request.form.get("next") or "/football"
    if not next_url.startswith("/"):
        abort(400)
    return _with_client_cookie(make_response(redirect(next_url)))


@football_bp.post("/favorite/team/<int:team_id>/toggle")
def favorite_team_toggle(team_id: int):
    client_id = ensure_client_id()
    Team.query.get_or_404(team_id)
    existing = Favorite.query.filter_by(client_id=client_id, kind="team", entity_id=team_id).first()
    if existing:
        db.session.delete(existing)
    else:
        db.session.add(Favorite(client_id=client_id, kind="team", entity_id=team_id))
    db.session.commit()

    next_url = request.form.get("next") or url_for("football.team_view", team_id=team_id)
    if not next_url.startswith("/"):
        abort(400)
    return _with_client_cookie(make_response(redirect(next_url)))


