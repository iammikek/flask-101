"""Auth endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.exceptions import UnauthorizedError
from app.security import create_token, require_auth
from app.services.user import UserService
from app.validators import validate_or_raise

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    validate_or_raise(
        data,
        {
            "email": ["required", "email", "min:5", "max:255"],
            "password": ["required", "string", "min:8", "max:128"],
        },
    )
    user = UserService.create(str(data["email"]).strip(), str(data["password"]))
    return jsonify(user), 201


@bp.post("/login")
def login():
    # Prefer form (OAuth2-style), then JSON, then query.
    username = request.form.get("username") or request.form.get("email")
    password = request.form.get("password")
    if not username or not password:
        body = request.get_json(silent=True) or {}
        username = username or body.get("username") or body.get("email")
        password = password or body.get("password")
    if not username or not password:
        username = username or request.args.get("username") or request.args.get("email")
        password = password or request.args.get("password")

    if not username or not password:
        raise UnauthorizedError("Incorrect email or password")

    user = UserService.authenticate(str(username), str(password))
    if user is None:
        response = jsonify({"detail": "Incorrect email or password"})
        response.status_code = 401
        response.headers["WWW-Authenticate"] = "Bearer"
        return response

    token = create_token(user)
    return jsonify({"access_token": token, "token_type": "bearer"})


@bp.get("/me")
def me():
    user = require_auth()
    return jsonify({"id": user["id"], "email": user["email"]})
