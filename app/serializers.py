"""Response serializers."""

from __future__ import annotations

from typing import Any


def serialize_user(row: Any) -> dict[str, Any]:
    return {"id": int(row["id"]), "email": row["email"]}


def serialize_category(row: Any) -> dict[str, Any]:
    return {
        "id": int(row["id"]),
        "name": row["name"],
        "description": row["description"],
    }


def serialize_item(row: Any) -> dict[str, Any]:
    category = None
    if row["cat_id"] is not None:
        category = {
            "id": int(row["cat_id"]),
            "name": row["cat_name"],
            "description": row["cat_description"],
        }
    return {
        "id": int(row["id"]),
        "name": row["name"],
        "description": row["description"],
        "price": float(row["price"]),
        "category_id": int(row["category_id"]) if row["category_id"] is not None else None,
        "category": category,
    }


def paginate(items: list[Any], total: int, skip: int, limit: int) -> dict[str, Any]:
    return {"items": items, "total": total, "skip": skip, "limit": limit}
