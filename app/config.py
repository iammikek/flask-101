"""Application configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Config:
    host: str = "127.0.0.1"
    port: int = 8011
    db_path: str = str(ROOT / "database" / "database.sqlite")
    jwt_secret: str = "change-me-in-production"
    cors_origins: tuple[str, ...] = (
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5180",
        "http://localhost:8011",
    )

    @classmethod
    def from_env(cls) -> Config:
        host = os.getenv("APP_HOST", "127.0.0.1")
        port = 8011
        listen = os.getenv("X_LISTEN") or os.getenv("PORT")
        if listen:
            if ":" in listen:
                host_part, port_part = listen.rsplit(":", 1)
                if host_part:
                    host = host_part
                port = int(port_part)
            else:
                port = int(listen)

        db_path = os.getenv("DB_DATABASE", str(ROOT / "database" / "database.sqlite"))
        if not os.path.isabs(db_path):
            db_path = str(ROOT / db_path)

        cors = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://localhost:5173,http://localhost:5180,http://localhost:8011",
        )
        origins = tuple(o.strip() for o in cors.split(",") if o.strip())

        return cls(
            host=host,
            port=port,
            db_path=db_path,
            jwt_secret=os.getenv("JWT_SECRET", "change-me-in-production"),
            cors_origins=origins,
        )
