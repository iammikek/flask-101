.PHONY: serve test migrate docker-up docker-down

serve:
	PORT=8011 APP_HOST=127.0.0.1 python run.py

test:
	pytest tests/ -v

migrate:
	python -c "from app.config import Config; from app.db import init_db; init_db(Config.from_env().db_path); print('Migrated.')"

docker-up:
	docker compose up --build

docker-down:
	docker compose down
