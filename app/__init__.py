"""Flask application factory for flask-101."""

from __future__ import annotations

import os

from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.db import close_db, init_db
from app.exceptions import DomainError


def create_app(config: Config | None = None) -> Flask:
    cfg = config or Config.from_env()
    application = Flask(__name__)
    application.config["APP_CONFIG"] = cfg
    application.config["JWT_SECRET"] = cfg.jwt_secret

    CORS(
        application,
        origins=cfg.cors_origins,
        supports_credentials=True,
    )

    @application.errorhandler(DomainError)
    def handle_domain_error(exc: DomainError):
        body: dict = {"detail": exc.detail}
        if exc.code:
            body["code"] = exc.code
        return jsonify(body), exc.status

    @application.errorhandler(401)
    def handle_unauthorized(exc):
        detail = getattr(exc, "description", None) or "Unauthorized"
        if detail == "Unauthorized":
            return jsonify({"detail": "Unauthorized"}), 401
        return jsonify({"detail": detail}), 401

    @application.teardown_appcontext
    def _close_db(_exc=None):
        close_db()

    from app.blueprints.auth import bp as auth_bp
    from app.blueprints.categories import bp as categories_bp
    from app.blueprints.health import bp as health_bp
    from app.blueprints.items import bp as items_bp

    application.register_blueprint(health_bp)
    application.register_blueprint(auth_bp)
    application.register_blueprint(categories_bp)
    application.register_blueprint(items_bp)

    # Ensure schema exists for the configured database path.
    with application.app_context():
        init_db(cfg.db_path)

    return application


def main() -> None:
    cfg = Config.from_env()
    app = create_app(cfg)
    app.run(host=cfg.host, port=cfg.port, debug=os.getenv("FLASK_DEBUG") == "1")


if __name__ == "__main__":
    main()
