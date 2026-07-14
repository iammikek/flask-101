"""Item endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.security import require_auth
from app.services.item import ItemService
from app.validators import validate_or_raise

bp = Blueprint("items", __name__, url_prefix="/items")


@bp.get("/stats/summary")
def item_stats():
    return jsonify(ItemService.get_stats())


def _parse_int(value, default: int) -> int:
    if value is None or value == "":
        return default
    return int(float(value))


@bp.get("")
def list_items():
    try:
        skip = _parse_int(request.args.get("skip"), 0)
        limit = _parse_int(request.args.get("limit"), 10)
    except (TypeError, ValueError):
        skip = request.args.get("skip")
        limit = request.args.get("limit")

    raw = {
        "skip": skip,
        "limit": limit,
        "min_price": request.args.get("min_price"),
        "max_price": request.args.get("max_price"),
        "category_id": request.args.get("category_id"),
        "name_contains": request.args.get("name_contains"),
    }
    validate_or_raise(
        raw,
        {
            "skip": ["integer", "min:0"],
            "limit": ["integer", "min:1", "max:100"],
            "min_price": ["nullable", "numeric", "gt:0"],
            "max_price": ["nullable", "numeric", "gt:0"],
            "category_id": ["nullable", "integer", "min:1"],
            "name_contains": ["nullable", "string", "min:1", "max:255"],
        },
    )
    skip = max(0, int(raw["skip"]))
    limit = min(100, max(1, int(raw["limit"])))
    filters = {
        "min_price": float(raw["min_price"]) if raw["min_price"] not in (None, "") else None,
        "max_price": float(raw["max_price"]) if raw["max_price"] not in (None, "") else None,
        "category_id": int(raw["category_id"]) if raw["category_id"] not in (None, "") else None,
        "name_contains": raw["name_contains"] or None,
    }
    return jsonify(ItemService.list_items(skip=skip, limit=limit, filters=filters))


@bp.get("/<int:item_id>")
def show_item(item_id: int):
    return jsonify(ItemService.get_by_id(item_id))


@bp.post("")
def create_item():
    require_auth()
    data = request.get_json(silent=True) or {}
    validate_or_raise(
        data,
        {
            "name": ["required", "string", "min:1", "max:255"],
            "description": ["nullable", "string"],
            "price": ["required", "numeric", "gt:0"],
            "category_id": ["nullable", "integer", "min:1"],
        },
    )
    description = data.get("description")
    if description == "":
        description = None
    category_id = data.get("category_id")
    if category_id == "":
        category_id = None
    elif category_id is not None:
        category_id = int(category_id)

    item = ItemService.create(
        name=str(data["name"]).strip(),
        description=description,
        price=float(data["price"]),
        category_id=category_id,
    )
    return jsonify(item), 201


@bp.patch("/<int:item_id>")
def update_item(item_id: int):
    require_auth()
    data = request.get_json(silent=True) or {}
    return jsonify(ItemService.update(item_id, data))


@bp.delete("/<int:item_id>")
def delete_item(item_id: int):
    require_auth()
    ItemService.delete(item_id)
    return ("", 204)
