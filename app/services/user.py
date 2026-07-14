"""User service."""

from __future__ import annotations

from typing import Any

from app.db import get_db
from app.exceptions import UserEmailExistsError
from app.security import hash_password, verify_password
from app.serializers import serialize_user


class UserService:
    @staticmethod
    def create(email: str, password: str) -> dict[str, Any]:
        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            raise UserEmailExistsError(email)
        hashed = hash_password(password)
        cur = db.execute(
            "INSERT INTO users (email, password) VALUES (?, ?)",
            (email, hashed),
        )
        db.commit()
        row = db.execute("SELECT id, email FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return serialize_user(row)

    @staticmethod
    def authenticate(email: str, password: str) -> dict[str, Any] | None:
        row = get_db().execute(
            "SELECT id, email, password FROM users WHERE email = ?",
            (email,),
        ).fetchone()
        if row is None or not verify_password(password, row["password"]):
            return None
        return {"id": row["id"], "email": row["email"]}

    @staticmethod
    def get_by_id(user_id: int) -> dict[str, Any] | None:
        row = get_db().execute("SELECT id, email FROM users WHERE id = ?", (user_id,)).fetchone()
        return serialize_user(row) if row else None
