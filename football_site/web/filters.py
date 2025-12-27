from __future__ import annotations

from datetime import datetime
from typing import Optional

from flask import Flask


def register_filters(app: Flask) -> None:
    @app.template_filter("match_status_cn")
    def match_status_cn(status: str) -> str:
        status = (status or "").strip().lower()
        if status in {"finished", "ft", "fulltime"}:
            return "已结束"
        if status in {"scheduled", "fixture"}:
            return "未开始"
        if status in {"live", "playing"}:
            return "进行中"
        return "未知"

    @app.template_filter("dt_cn")
    def dt_cn(dt: Optional[datetime]) -> str:
        if not dt:
            return "-"
        # naive datetime; display as yyyy-mm-dd hh:mm
        return dt.strftime("%Y-%m-%d %H:%M")


