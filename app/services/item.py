"""Item service."""

from __future__ import annotations

from typing import Any

from app.db import get_db
from app.exceptions import ItemNotFoundError
from app.serializers import paginate, serialize_item
from app.services.category import CategoryService

ITEM_SELECT = """
SELECT i.*, c.id AS cat_id, c.name AS cat_name, c.description AS cat_description
FROM items i
LEFT JOIN categories c ON c.id = i.category_id
"""


class ItemService:
    @staticmethod
    def list_items(
        skip: int = 0,
        limit: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        filters = filters or {}
        where, params = ItemService._build_filter_clause(filters)
        db = get_db()
        total_row = db.execute(
            f"SELECT COUNT(*) AS count FROM items i{where}",
            params,
        ).fetchone()
        total = total_row["count"]
        rows = db.execute(
            f"{ITEM_SELECT}{where} ORDER BY i.id LIMIT ? OFFSET ?",
            [*params, limit, skip],
        ).fetchall()
        return paginate([serialize_item(r) for r in rows], total, skip, limit)

    @staticmethod
    def get_by_id(item_id: int) -> dict[str, Any]:
        row = get_db().execute(f"{ITEM_SELECT} WHERE i.id = ?", (item_id,)).fetchone()
        if row is None:
            raise ItemNotFoundError(item_id)
        return serialize_item(row)

    @staticmethod
    def create(
        name: str,
        description: str | None,
        price: float,
        category_id: int | None,
    ) -> dict[str, Any]:
        if category_id is not None:
            CategoryService.get_by_id(category_id)
        price_str = f"{float(price):.2f}"
        db = get_db()
        cur = db.execute(
            "INSERT INTO items (name, description, price, category_id) VALUES (?, ?, ?, ?)",
            (name, description, price_str, category_id),
        )
        db.commit()
        return ItemService.get_by_id(int(cur.lastrowid))

    @staticmethod
    def update(item_id: int, data: dict[str, Any]) -> dict[str, Any]:
        current = ItemService.get_by_id(item_id)
        name = current["name"]
        description = current["description"]
        price = f"{float(current['price']):.2f}"
        category_id = current["category_id"]

        if "name" in data and data["name"] is not None:
            name = str(data["name"])
        if "description" in data:
            description = data["description"]
        if "price" in data and data["price"] is not None:
            price = f"{float(data['price']):.2f}"
        if "category_id" in data:
            if data["category_id"] is None:
                category_id = None
            else:
                CategoryService.get_by_id(int(data["category_id"]))
                category_id = int(data["category_id"])

        db = get_db()
        db.execute(
            "UPDATE items SET name = ?, description = ?, price = ?, category_id = ? WHERE id = ?",
            (name, description, price, category_id, item_id),
        )
        db.commit()
        return ItemService.get_by_id(item_id)

    @staticmethod
    def delete(item_id: int) -> None:
        ItemService.get_by_id(item_id)
        db = get_db()
        db.execute("DELETE FROM items WHERE id = ?", (item_id,))
        db.commit()

    @staticmethod
    def get_stats() -> dict[str, Any]:
        db = get_db()
        total = db.execute("SELECT COUNT(*) AS count FROM items").fetchone()["count"]
        if total == 0:
            return {
                "total_items": 0,
                "average_price": 0.0,
                "min_price": None,
                "max_price": None,
                "uncategorized_count": 0,
                "by_category": [],
            }

        aggregate = db.execute(
            "SELECT AVG(CAST(price AS REAL)) AS avg_price, "
            "MIN(CAST(price AS REAL)) AS min_price, "
            "MAX(CAST(price AS REAL)) AS max_price FROM items"
        ).fetchone()
        uncategorized = db.execute(
            "SELECT COUNT(*) AS count FROM items WHERE category_id IS NULL"
        ).fetchone()["count"]
        category_rows = db.execute(
            """
            SELECT categories.id AS category_id, categories.name AS category_name,
                   COUNT(items.id) AS item_count, AVG(CAST(items.price AS REAL)) AS average_price
            FROM items
            INNER JOIN categories ON categories.id = items.category_id
            GROUP BY categories.id, categories.name
            ORDER BY categories.name
            """
        ).fetchall()

        by_category = [
            {
                "category_id": int(row["category_id"]),
                "category_name": row["category_name"],
                "item_count": int(row["item_count"]),
                "average_price": round(float(row["average_price"]), 2),
            }
            for row in category_rows
        ]

        return {
            "total_items": total,
            "average_price": round(float(aggregate["avg_price"]), 2),
            "min_price": round(float(aggregate["min_price"]), 2),
            "max_price": round(float(aggregate["max_price"]), 2),
            "uncategorized_count": uncategorized,
            "by_category": by_category,
        }

    @staticmethod
    def _build_filter_clause(filters: dict[str, Any]) -> tuple[str, list[Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if filters.get("min_price") is not None:
            clauses.append("CAST(i.price AS REAL) >= ?")
            params.append(float(filters["min_price"]))
        if filters.get("max_price") is not None:
            clauses.append("CAST(i.price AS REAL) <= ?")
            params.append(float(filters["max_price"]))
        if filters.get("category_id") is not None:
            clauses.append("i.category_id = ?")
            params.append(int(filters["category_id"]))
        if filters.get("name_contains"):
            clauses.append("LOWER(i.name) LIKE ?")
            params.append(f"%{str(filters['name_contains']).lower()}%")
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        return where, params
