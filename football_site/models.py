from __future__ import annotations

from datetime import datetime

from .db import db


def utcnow() -> datetime:
    return datetime.utcnow()


class Source(db.Model):
    __tablename__ = "fs_sources"

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)  # e.g. football_data_uk, wikidata
    name = db.Column(db.String(200), nullable=False)
    kind = db.Column(db.String(50), nullable=False)  # csv, api, html
    base_url = db.Column(db.String(500))
    license_hint = db.Column(db.String(500))

    etag = db.Column(db.String(200))
    last_modified = db.Column(db.String(200))
    last_fetched_at = db.Column(db.DateTime)
    last_success_at = db.Column(db.DateTime)
    last_error = db.Column(db.Text)
    last_warning = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class League(db.Model):
    __tablename__ = "fs_leagues"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)  # EPL, LIGA, SERIEA, BUNDES, L1, CSL
    name = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(80))

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class LeagueSeason(db.Model):
    __tablename__ = "fs_league_seasons"
    __table_args__ = (
        db.UniqueConstraint("league_id", "season", name="uq_fs_league_season"),
    )

    id = db.Column(db.Integer, primary_key=True)
    league_id = db.Column(db.Integer, db.ForeignKey("fs_leagues.id"), nullable=False)
    season = db.Column(db.String(20), nullable=False)  # e.g. 2526, 2025
    source_id = db.Column(db.Integer, db.ForeignKey("fs_sources.id"))

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    league = db.relationship("League", backref=db.backref("seasons", lazy=True))
    source = db.relationship("Source")


class Team(db.Model):
    __tablename__ = "fs_teams"
    __table_args__ = (
        db.UniqueConstraint("league_season_id", "normalized_name", name="uq_fs_team_league_name"),
    )

    id = db.Column(db.Integer, primary_key=True)
    league_season_id = db.Column(db.Integer, db.ForeignKey("fs_league_seasons.id"), nullable=False)

    name = db.Column(db.String(200), nullable=False)
    normalized_name = db.Column(db.String(200), nullable=False, index=True)
    short_name = db.Column(db.String(80))

    # optional Wikidata enrichment
    qid = db.Column(db.String(20), index=True)
    country = db.Column(db.String(80))
    founded_year = db.Column(db.Integer)
    homepage = db.Column(db.String(300))

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    league_season = db.relationship("LeagueSeason", backref=db.backref("teams", lazy=True))


class TeamAlias(db.Model):
    __tablename__ = "fs_team_aliases"
    __table_args__ = (
        db.UniqueConstraint("team_id", "alias", name="uq_fs_team_alias"),
    )

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("fs_teams.id"), nullable=False)
    alias = db.Column(db.String(200), nullable=False, index=True)
    source_id = db.Column(db.Integer, db.ForeignKey("fs_sources.id"))

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    team = db.relationship("Team", backref=db.backref("aliases", lazy=True, cascade="all, delete-orphan"))
    source = db.relationship("Source")


class Player(db.Model):
    __tablename__ = "fs_players"
    __table_args__ = (
        db.UniqueConstraint("league_season_id", "normalized_name", "birth_date", name="uq_fs_player_identity"),
    )

    id = db.Column(db.Integer, primary_key=True)
    league_season_id = db.Column(db.Integer, db.ForeignKey("fs_league_seasons.id"), nullable=False)

    name = db.Column(db.String(200), nullable=False)
    normalized_name = db.Column(db.String(200), nullable=False, index=True)
    birth_date = db.Column(db.Date)

    nationality = db.Column(db.String(80))
    position = db.Column(db.String(80))
    current_team_id = db.Column(db.Integer, db.ForeignKey("fs_teams.id"))

    qid = db.Column(db.String(20), index=True)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    league_season = db.relationship("LeagueSeason", backref=db.backref("players", lazy=True))
    current_team = db.relationship("Team")


class Match(db.Model):
    __tablename__ = "fs_matches"
    __table_args__ = (
        db.UniqueConstraint("league_season_id", "source_key", name="uq_fs_match_source_key"),
        db.Index("ix_fs_match_league_kickoff", "league_season_id", "kickoff_utc"),
    )

    id = db.Column(db.Integer, primary_key=True)
    league_season_id = db.Column(db.Integer, db.ForeignKey("fs_league_seasons.id"), nullable=False)

    matchday = db.Column(db.Integer)
    kickoff_utc = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False, default="scheduled")  # scheduled/finished

    home_team_id = db.Column(db.Integer, db.ForeignKey("fs_teams.id"), nullable=False)
    away_team_id = db.Column(db.Integer, db.ForeignKey("fs_teams.id"), nullable=False)
    home_score = db.Column(db.Integer)
    away_score = db.Column(db.Integer)

    venue = db.Column(db.String(200))
    referee = db.Column(db.String(200))

    source_id = db.Column(db.Integer, db.ForeignKey("fs_sources.id"))
    source_key = db.Column(db.String(200), nullable=False)  # stable per source (e.g. date+teams)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    league_season = db.relationship("LeagueSeason", backref=db.backref("matches", lazy=True))
    home_team = db.relationship("Team", foreign_keys=[home_team_id])
    away_team = db.relationship("Team", foreign_keys=[away_team_id])
    source = db.relationship("Source")


class IngestionRun(db.Model):
    __tablename__ = "fs_ingestion_runs"

    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.Integer, db.ForeignKey("fs_sources.id"), nullable=False)
    started_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    ended_at = db.Column(db.DateTime)
    ok = db.Column(db.Boolean, default=False, nullable=False)
    error = db.Column(db.Text)
    metrics_json = db.Column(db.Text)

    source = db.relationship("Source")


class Client(db.Model):
    __tablename__ = "fs_clients"

    id = db.Column(db.String(36), primary_key=True)  # uuid4
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    last_seen_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class Favorite(db.Model):
    __tablename__ = "fs_favorites"
    __table_args__ = (
        db.UniqueConstraint("client_id", "kind", "entity_id", name="uq_fs_favorite"),
    )

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.String(36), db.ForeignKey("fs_clients.id"), nullable=False, index=True)
    kind = db.Column(db.String(20), nullable=False)  # team/player
    entity_id = db.Column(db.Integer, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    client = db.relationship("Client", backref=db.backref("favorites", lazy=True, cascade="all, delete-orphan"))


class CorrectionSubmission(db.Model):
    __tablename__ = "fs_corrections"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.String(36), db.ForeignKey("fs_clients.id"), nullable=False)
    entity_kind = db.Column(db.String(20), nullable=False)  # league/match/team/player
    entity_id = db.Column(db.Integer)
    payload_json = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default="pending", nullable=False)  # pending/approved/rejected
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    client = db.relationship("Client")


