"""Password hashing and JWT helpers."""

from __future__ import annotations

import time
from typing import Any

import bcrypt
import jwt
from flask import current_app, g, request

from app.db import get_db
from app.exceptions import UnauthorizedError


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=10)).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def create_token(user: dict[str, Any]) -> str:
    now = int(time.time())
    payload = {
        "sub": str(user["id"]),
        "email": user["email"],
        "iat": now,
        "exp": now + 3600,
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")


def decode_token(token: str) -> dict[str, Any] | None:
    try:
        payload = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
        )
        return {"sub": int(payload["sub"]), "email": str(payload["email"])}
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        return None


def get_bearer_token() -> str | None:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[7:].strip()
    return token or None


def get_current_user() -> dict[str, Any]:
    if "current_user" in g:
        return g.current_user

    token = get_bearer_token()
    if not token:
        raise UnauthorizedError()

    payload = decode_token(token)
    if not payload:
        raise UnauthorizedError()

    row = get_db().execute("SELECT id, email FROM users WHERE id = ?", (payload["sub"],)).fetchone()
    if row is None:
        raise UnauthorizedError()

    user = {"id": row["id"], "email": row["email"]}
    g.current_user = user
    return user


def require_auth() -> dict[str, Any]:
    return get_current_user()
