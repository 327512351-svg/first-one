from __future__ import annotations

import json
import re
import uuid
from datetime import datetime
from typing import Any, Optional

from flask import request

from ..db import db
from ..models import Client


def norm_name(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def ensure_client_id() -> str:
    client_id = request.cookies.get("fs_client_id")
    if client_id and len(client_id) == 36:
        c = Client.query.get(client_id)
        if c:
            c.last_seen_at = datetime.utcnow()
            db.session.commit()
            return client_id

    client_id = str(uuid.uuid4())
    c = Client(id=client_id)
    db.session.add(c)
    db.session.commit()
    return client_id


def json_dumps(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def safe_int(v: Any) -> Optional[int]:
    try:
        if v is None:
            return None
        if isinstance(v, int):
            return v
        s = str(v).strip()
        if not s:
            return None
        return int(float(s))
    except Exception:
        return None


