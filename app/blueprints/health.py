"""Health endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify

from app.db import get_db

bp = Blueprint("health", __name__)


@bp.get("/")
def root():
    return jsonify({"message": "Hello from flask-101"})


@bp.get("/health")
def health():
    get_db().execute("SELECT 1").fetchone()
    return jsonify({"status": "ok"})
