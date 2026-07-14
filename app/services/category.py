"""Category service."""

from __future__ import annotations

from typing import Any

from app.db import get_db
from app.exceptions import CategoryInUseError, CategoryNameExistsError, CategoryNotFoundError
from app.serializers import paginate, serialize_category


class CategoryService:
    @staticmethod
    def list_categories(skip: int = 0, limit: int = 10) -> dict[str, Any]:
        db = get_db()
        total = db.execute("SELECT COUNT(*) AS count FROM categories").fetchone()["count"]
        rows = db.execute(
            "SELECT * FROM categories ORDER BY id LIMIT ? OFFSET ?",
            (limit, skip),
        ).fetchall()
        return paginate([serialize_category(r) for r in rows], total, skip, limit)

    @staticmethod
    def get_by_id(category_id: int) -> dict[str, Any]:
        row = get_db().execute("SELECT * FROM categories WHERE id = ?", (category_id,)).fetchone()
        if row is None:
            raise CategoryNotFoundError(category_id)
        return serialize_category(row)

    @staticmethod
    def create(name: str, description: str | None = None) -> dict[str, Any]:
        CategoryService._ensure_unique_name(name)
        db = get_db()
        cur = db.execute(
            "INSERT INTO categories (name, description) VALUES (?, ?)",
            (name, description),
        )
        db.commit()
        return CategoryService.get_by_id(int(cur.lastrowid))

    @staticmethod
    def update(category_id: int, data: dict[str, Any]) -> dict[str, Any]:
        current = CategoryService.get_by_id(category_id)
        name = current["name"]
        description = current["description"]

        if "name" in data and data["name"] is not None:
            name = str(data["name"])
            CategoryService._ensure_unique_name(name, exclude_id=category_id)
        if "description" in data:
            description = data["description"]

        db = get_db()
        db.execute(
            "UPDATE categories SET name = ?, description = ? WHERE id = ?",
            (name, description, category_id),
        )
        db.commit()
        return CategoryService.get_by_id(category_id)

    @staticmethod
    def delete(category_id: int) -> None:
        CategoryService.get_by_id(category_id)
        db = get_db()
        in_use = db.execute(
            "SELECT COUNT(*) AS count FROM items WHERE category_id = ?",
            (category_id,),
        ).fetchone()["count"]
        if in_use:
            raise CategoryInUseError()
        db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        db.commit()

    @staticmethod
    def _ensure_unique_name(name: str, exclude_id: int | None = None) -> None:
        if exclude_id is None:
            row = get_db().execute("SELECT id FROM categories WHERE name = ?", (name,)).fetchone()
        else:
            row = get_db().execute(
                "SELECT id FROM categories WHERE name = ? AND id != ?",
                (name, exclude_id),
            ).fetchone()
        if row:
            raise CategoryNameExistsError(name)
