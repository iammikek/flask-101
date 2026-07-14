"""Category endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.security import require_auth
from app.services.category import CategoryService
from app.validators import validate_or_raise

bp = Blueprint("categories", __name__, url_prefix="/categories")


@bp.get("")
def list_categories():
    skip = max(0, int(request.args.get("skip", 0) or 0))
    limit = int(request.args.get("limit", 10) or 10)
    limit = min(max(limit, 1), 100)
    return jsonify(CategoryService.list_categories(skip=skip, limit=limit))


@bp.get("/<int:category_id>")
def show_category(category_id: int):
    return jsonify(CategoryService.get_by_id(category_id))


@bp.post("")
def create_category():
    require_auth()
    data = request.get_json(silent=True) or {}
    validate_or_raise(
        data,
        {
            "name": ["required", "string", "min:1", "max:100"],
            "description": ["nullable", "string"],
        },
    )
    description = data.get("description")
    if description == "":
        description = None
    category = CategoryService.create(str(data["name"]).strip(), description)
    return jsonify(category), 201


@bp.patch("/<int:category_id>")
def update_category(category_id: int):
    require_auth()
    data = request.get_json(silent=True) or {}
    return jsonify(CategoryService.update(category_id, data))


@bp.delete("/<int:category_id>")
def delete_category(category_id: int):
    require_auth()
    CategoryService.delete(category_id)
    return ("", 204)
