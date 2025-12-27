from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, redirect, request

from .db import db
from .web.routes import football_bp
from .web.filters import register_filters


def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    # instance/ directory (for sqlite db etc)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    app.config["SECRET_KEY"] = os.environ.get("FOOTBALL_SITE_SECRET_KEY", "dev-secret-key-change")
    db_path = os.environ.get("FOOTBALL_SITE_DB", str(Path(app.instance_path) / "football_site.db"))
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    register_filters(app)

    app.register_blueprint(football_bp, url_prefix="/football")

    @app.get("/")
    def root():
        return redirect("/football")

    @app.get("/robots.txt")
    def robots_txt():
        # Default: allow crawling of public pages; adjust as needed in production.
        return (
            "User-agent: *\n"
            "Disallow:\n"
            "Sitemap:\n",
            200,
            {"Content-Type": "text/plain; charset=utf-8"},
        )

    @app.after_request
    def set_cache_headers(resp):
        # Short cache by default; football data updates are periodic.
        if request.path.startswith("/football"):
            resp.headers.setdefault("Cache-Control", "public, max-age=60")
        return resp

    return app


