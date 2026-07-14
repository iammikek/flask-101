"""Shared pytest fixtures."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TEST_DB = ROOT / "database" / "test.sqlite"

os.environ["DB_DATABASE"] = str(TEST_DB)
os.environ["JWT_SECRET"] = "test-jwt-secret-for-flask-101-tests"
os.environ["APP_HOST"] = "127.0.0.1"
os.environ["PORT"] = "8011"


@pytest.fixture()
def app():
    from app import create_app
    from app.config import Config
    from app.db import init_db, reset_tables

    cfg = Config(
        host="127.0.0.1",
        port=8011,
        db_path=str(TEST_DB),
        jwt_secret="test-jwt-secret-for-flask-101-tests",
    )
    init_db(cfg.db_path)
    reset_tables(cfg.db_path)
    application = create_app(cfg)
    application.config.update(TESTING=True)
    yield application
    reset_tables(cfg.db_path)


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_headers(client):
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "secret123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "secret123"},
        content_type="application/x-www-form-urlencoded",
    )
    token = response.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
