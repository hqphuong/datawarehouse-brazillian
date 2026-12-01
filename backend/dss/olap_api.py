"""OLAP metadata and dynamic query endpoints (``/api/olap/*``)."""

from __future__ import annotations

import threading

from flask import Blueprint, current_app, jsonify, request

from . import bi_service as S
from . import bi_validation as V
from .api_errors import register_error_handlers

bp = Blueprint("olap", __name__, url_prefix="/api/olap")
register_error_handlers(bp)

_META_LOCK = threading.Lock()
_META_CACHE: dict | None = None


def warm_olap_metadata() -> None:
    global _META_CACHE
    try:
        value = S.get_olap_metadata()
        with _META_LOCK:
            _META_CACHE = value
    except Exception:  # pragma: no cover
        pass


@bp.get("/metadata")
def get_olap_metadata():
    global _META_CACHE
    current_app.logger.info("Fetching OLAP metadata")
    if current_app.config.get("TESTING"):
        return jsonify(S.get_olap_metadata())
    with _META_LOCK:
        cached = _META_CACHE
    if cached is not None:
        return jsonify(cached)
    value = S.get_olap_metadata()
    with _META_LOCK:
        _META_CACHE = value
    return jsonify(value)


@bp.post("/query")
def run_olap_query():
    payload = V.olap_payload(request.get_json(silent=True))
    current_app.logger.info("Running OLAP query: %s", payload)
    return jsonify(S.get_olap_query(payload))
