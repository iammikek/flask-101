# Getting Fast at Flask

A minimal **API-only** Flask application in the *-101 family. It mirrors the JSON API contract of [laravel-101](https://github.com/iammikek/laravel-101) and [fastAPI-101](https://github.com/iammikek/fastAPI-101) with JWT auth, SQLite persistence, and pytest feature tests — but **no server-rendered shop UI**.

**Audience:** Laravel / Python developers comparing a lightweight WSGI stack to FastAPI and Django, using the same items/categories API.

## API-only by design

Other *-101 projects (Laravel, Django, Orchestr) include a `/shop` browser UI with session auth and HTML templates. **flask-101 deliberately omits that layer.**

Flask *can* render Jinja templates, but Django already covers the Python monolith + shop path. This project focuses on what Flask is often chosen for: a lean, explicit JSON REST API with blueprints and a thin service layer. Use any client (curl, Postman, SPA, mobile) against the same endpoints as laravel-101.

## What's included

1. **Flask** REST API on port **8011**
2. **SQLite** via the stdlib `sqlite3` module
3. **JWT auth** — register, login (form-urlencoded `username`/`password`), Bearer on writes
4. **Services** — `UserService`, `CategoryService`, `ItemService`
5. **Domain exceptions** with `{ detail, code }` error responses
6. **Pagination** — `{ items, total, skip, limit }` plus item filters
7. **Stats** — `GET /items/stats/summary`
8. **19 pytest feature tests** (express-101 / nest-101 scope)
9. Dockerfile, docker-compose, GitHub Actions CI, Makefile

## Quick Start

### Local (SQLite)

```bash
cd flask-101
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
make serve
```

Open **http://127.0.0.1:8011/** — hello message  
**http://127.0.0.1:8011/items** — JSON list

### Tests

```bash
make test
# or: pytest tests/ -v
```

### Docker

```bash
docker compose up --build
```

API on **http://localhost:8011**.

## Project Structure

```
flask-101/
├── app/
│   ├── blueprints/      # health, auth, categories, items
│   ├── services/        # User, Category, Item
│   ├── config.py
│   ├── db.py
│   ├── security.py
│   ├── validators.py
│   └── exceptions.py
├── database/schema.sql
├── tests/feature/       # 19 feature tests
├── run.py
├── Dockerfile
├── docker-compose.yml
└── Makefile
```

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` / `X_LISTEN` | `8011` | Listen port |
| `APP_HOST` | `127.0.0.1` | Bind address (`0.0.0.0` in Docker) |
| `DB_DATABASE` | `database/database.sqlite` | SQLite file path |
| `JWT_SECRET` | `change-me-in-production` | HS256 signing secret |
| `CORS_ORIGINS` | localhost SPA ports | Allowed browser origins |

## API Endpoints

| Path | Method | Auth | Purpose |
|------|--------|------|---------|
| `/` | GET | — | Hello message |
| `/health` | GET | — | Health check |
| `/auth/register` | POST | — | Create user |
| `/auth/login` | POST | — | Get JWT (form `username` + `password`) |
| `/auth/me` | GET | JWT | Current user |
| `/categories` | GET/POST | JWT on POST | List/create |
| `/categories/{id}` | GET/PATCH/DELETE | JWT on writes | CRUD |
| `/items` | GET/POST | JWT on POST | List/create |
| `/items/stats/summary` | GET | — | Statistics |
| `/items/{id}` | GET/PATCH/DELETE | JWT on writes | CRUD |

Query params on `GET /items`: `skip`, `limit`, `category_id`, `name_contains`, `min_price`, `max_price`.

## Laravel → Flask Mapping

| Laravel | flask-101 |
|---------|-----------|
| Sanctum / jwt-auth | PyJWT `Authorization: Bearer` |
| Controllers | Flask blueprints |
| Form Requests | `validators.py` (Laravel-style messages) |
| Eloquent | `sqlite3` + service layer |
| `paginate()` | `{ items, total, skip, limit }` |
| `@auth` middleware | `require_auth()` |

## *-101 Family

### API backends

| Repo | Port | Type | Stack |
|------|------|------|-------|
| [fastAPI-101](https://github.com/iammikek/fastAPI-101) | 8000 | API-only | FastAPI, SQLAlchemy |
| [django-101](https://github.com/iammikek/django-101) | 8001 | Monolith | Django + DRF + shop |
| [symfony-101](https://github.com/iammikek/symfony-101) | 8002 | Monolith | Symfony + shop |
| [laravel-101](https://github.com/iammikek/laravel-101) | 8003 | Monolith | Laravel + shop |
| [framework-x-101](https://github.com/iammikek/framework-x-101) | 8004 | Monolith | Framework X + shop |
| [orchestr-101](https://github.com/iammikek/orchestr-101) | 8005 | Monolith | Orchestr + shop |
| [nest-101](https://github.com/iammikek/nest-101) | 8006 | API-only | NestJS, TypeScript |
| [express-101](https://github.com/iammikek/express-101) | 8007 | API-only | Express, Vitest |
| [go-101](https://github.com/iammikek/go-101) | 8000* | API-only | Gin, GORM |
| [fortran-101](https://github.com/iammikek/fortran-101) | 8008 | API-only | Fortran, fpm |
| [java-101](https://github.com/iammikek/java-101) | 8009 | API-only | Spring Boot, JPA, Flyway |
| [dotNet-101](https://github.com/iammikek/dotNet-101) | 8010 | API-only | ASP.NET Core, xUnit |
| [**flask-101**](https://github.com/iammikek/flask-101) | **8011** | API-only | Flask, pytest |
| [rails-101](https://github.com/iammikek/rails-101) | 8012 | Monolith | Rails + shop |
| [geblang-101](https://github.com/iammikek/geblang-101) | 8013 | API-only | Geblang, SQLite |
| [gebweb-101](https://github.com/iammikek/gebweb-101) | 8014 | API-only | Geblang + Gebweb |
\* go-101 also uses port 8000 — run one backend at a time, or change port in config.

### Other clients

| Repo | Platform | Stack |
|------|----------|-------|
| [flutter-101](https://github.com/iammikek/flutter-101) | Mobile / desktop | Flutter (iOS, macOS, Android) |
| [react-101](https://github.com/iammikek/react-101) | Web browser | React 19, Vite, Vitest |
| [vue-101](https://github.com/iammikek/vue-101) | Web browser | Vue 3, Vite, Pinia |
| [alpine-101](https://github.com/iammikek/alpine-101) | Web browser | Alpine.js, Vite, Vitest |

### Suggested pairing

- **Compare Python APIs:** [fastAPI-101](https://github.com/iammikek/fastAPI-101) (8000) vs flask-101 (8011) vs [django-101](https://github.com/iammikek/django-101) (8001 monolith)
- **Compare minimal API-only backends:** [express-101](https://github.com/iammikek/express-101) (8007) or [nest-101](https://github.com/iammikek/nest-101) (8006) + flask-101
- **Pair with a client:** [react-101](https://github.com/iammikek/react-101), [vue-101](https://github.com/iammikek/vue-101), [alpine-101](https://github.com/iammikek/alpine-101), or [flutter-101](https://github.com/iammikek/flutter-101)

Catalogue: [automica.io/learning-101](https://automica.io/learning-101.html)

## Quick Reference

| Goal | Command |
|------|---------|
| Copy env | `cp .env.example .env` |
| Install | `pip install -r requirements-dev.txt` |
| Run local | `make serve` → http://127.0.0.1:8011 |
| Run tests | `make test` |
| Docker | `docker compose up --build` |
