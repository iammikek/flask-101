# Getting Fast at Flask

A step-by-step guide to a minimal [Flask](https://flask.palletsprojects.com/) API for **Laravel developers** reskilling onto Python. Same items/categories JSON contract as [laravel-101](https://github.com/iammikek/laravel-101) and [fastAPI-101](https://github.com/iammikek/fastAPI-101): JWT auth, SQLite, pagination, filters, stats, and feature tests — **API-only** (no `/shop` UI).

**Audience:** Laravel / PHP developers who know controllers, Form Requests, Eloquent, Sanctum, and Pest/PHPUnit, and want the same mental model on a lightweight WSGI stack (blueprints + explicit wiring, not Django’s batteries-included monolith).

| Laravel idea | Flask / this repo |
|--------------|-------------------|
| Controllers + `routes/api.php` | Blueprints under `app/blueprints/` |
| `auth:sanctum` middleware | `require_auth()` on write routes |
| Form Requests | `validators.py` (Laravel-style messages) |
| Eloquent / repositories | `sqlite3` + `app/services/` |
| `paginate()` | `{ items, total, skip, limit }` |
| PHPUnit / Pest | `pytest` + Flask `test_client()` |
| `composer.json` | `requirements.txt` / `requirements-dev.txt` |

**Related Python *-101s:** [fastAPI-101](https://github.com/iammikek/fastAPI-101) (typed ASGI + OpenAPI `/docs`) and [django-101](https://github.com/iammikek/django-101) (monolith + admin + shop). This repo is the **minimal explicit** API path. Full catalogue: [§ *-101 Family](#-101-family).

By the end you can start the API with one command, register/login with curl, and map every folder back to a Laravel concept.

---

## What's Included

1. **Flask 3** REST API on port **8011**
2. **SQLite** via the stdlib `sqlite3` module (foreign keys on)
3. **JWT auth** — register, login (form-urlencoded `username`/`password`), Bearer on writes + `/auth/me`
4. **Blueprints** under `app/blueprints/` (Laravel-style route groups)
5. **Service layer** — `UserService`, `CategoryService`, `ItemService`
6. **Domain errors** with `{ detail, code }` responses (same shape as laravel-101 / fastAPI-101)
7. **Pagination** — `{ items, total, skip, limit }` plus item filters
8. **Stats** — `GET /items/stats/summary` with per-category breakdown
9. **19 pytest feature tests** via Flask’s in-process `test_client`
10. Dockerfile, docker-compose, GitHub Actions CI (pytest + ruff), Makefile

Flask does **not** ship interactive OpenAPI like FastAPI’s `/docs`. Exercise the API with curl, Postman, or a *-101 client ([react-101](https://github.com/iammikek/react-101), [vue-101](https://github.com/iammikek/vue-101), …).

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Project Structure](#project-structure)
3. [Dependencies: `requirements.txt`](#dependencies-requirementstxt)
4. [App factory (Service Provider)](#app-factory-service-provider)
5. [Blueprints (Laravel Controllers)](#blueprints-laravel-controllers)
6. [Services (thin controllers)](#services-thin-controllers)
7. [Validation (Form Requests)](#validation-form-requests)
8. [JWT authentication (Sanctum)](#jwt-authentication-sanctum)
9. [Database & schema](#database--schema)
10. [Feature tests (PHPUnit / Pest)](#feature-tests-phpunit--pest)
11. [Docker & CI](#docker--ci)
12. [Laravel → Flask Mapping](#laravel--flask-mapping)
13. [Flask vs FastAPI for Laravel folks](#flask-vs-fastapi-for-laravel-folks)
14. [Quick Reference](#quick-reference)
15. [*-101 Family](#-101-family)

---

## Quick Start

**Pick one:** Docker **or** local Python — both use port **8011**, so don’t run them at the same time.

### Option A: Docker

```bash
cp .env.example .env   # optional
docker compose up --build
```

### Option B: Local Python

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
make serve
```

### Tests

```bash
source .venv/bin/activate
make test
# or: pytest tests/ -v
```

Then open:

- **http://localhost:8011** – API hello
- **http://localhost:8011/items** – JSON list
- **http://localhost:8011/health** – health check

**Note:** Local and Docker both use **SQLite** by default (`DB_DATABASE`). See `.env.example` for variables.

---

## Project Structure

```
flask-101/
├── run.py                      # Entry (like artisan serve / public/index.php)
├── app/
│   ├── __init__.py             # App factory, CORS, error handlers, blueprints
│   ├── config.py               # Env config (like config/*.php / .env)
│   ├── db.py                   # SQLite connection + migrate / reset
│   ├── security.py             # bcrypt + JWT + require_auth()
│   ├── validators.py           # Laravel-style validation messages
│   ├── serializers.py          # API Resources–style JSON shaping
│   ├── exceptions.py           # DomainError + {detail, code}
│   ├── blueprints/             # Route controllers (like app/Http/Controllers)
│   │   ├── health.py
│   │   ├── auth.py
│   │   ├── categories.py
│   │   └── items.py
│   └── services/               # Business logic (like app/Services)
│       ├── user.py
│       ├── category.py
│       └── item.py
├── database/schema.sql         # Reference schema
├── tests/
│   ├── conftest.py             # App + auth_headers fixtures
│   └── feature/                # 19 feature tests
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml              # pytest + ruff
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── .env.example
```

---

## Dependencies: `requirements.txt`

**What it is:** Python’s analogue of `composer.json` (lockfile optional; this learning repo pins loosely with `>=`).

| Package | Purpose | Laravel parallel |
|---------|---------|------------------|
| `flask` | WSGI web framework | Laravel HTTP kernel + routing |
| `flask-cors` | CORS middleware | `HandleCors` / Fruitcake |
| `PyJWT` | HS256 JWT create/verify | Sanctum / tymon/jwt-auth |
| `bcrypt` | Password hashing | `Hash::make()` |
| `python-dotenv` | Load `.env` | `vlucas/phpdotenv` |
| `gunicorn` | Production WSGI server | php-fpm / Octane (process model differs) |

Dev (`requirements-dev.txt`): `pytest`, `ruff` — like PHPUnit + Pint/PHP-CS-Fixer.

```bash
pip install -r requirements.txt       # runtime
pip install -r requirements-dev.txt   # runtime + tests + lint
```

---

## App factory (Service Provider)

**Laravel:** `bootstrap/app.php` + service providers register routes, middleware, exception handlers.

**flask-101:** `create_app()` in `app/__init__.py`:

1. Load `Config` from the environment
2. Attach CORS
3. Register `DomainError` → `{ detail, code }` JSON handlers
4. Register blueprints (`health`, `auth`, `categories`, `items`)
5. Run `init_db()` so SQLite tables exist on startup

```python
def create_app(config: Config | None = None) -> Flask:
    cfg = config or Config.from_env()
    application = Flask(__name__)
    # ... CORS, error handlers, blueprints, init_db ...
    return application
```

`run.py` calls that factory and serves on `APP_HOST`:`PORT` (default **8011**).

---

## Blueprints (Laravel Controllers)

**What they are:** Named route groups with a URL prefix — closer to Laravel route files + controllers than a single `routes/web.php` dump.

| Laravel | Flask |
|---------|-------|
| `Route::prefix('items')->group(...)` | `Blueprint(..., url_prefix="/items")` |
| Controller action | Function decorated with `@bp.get` / `@bp.post` / … |
| `request()->json()` | `request.get_json()` |
| `response()->json($data, 201)` | `return jsonify(data), 201` |

**Example (health):**

```python
bp = Blueprint("health", __name__)

@bp.get("/")
def root():
    return jsonify({"message": "Hello from flask-101"})

@bp.get("/health")
def health():
    return jsonify({"status": "ok"})
```

Auth lives under `/auth`, categories under `/categories`, items under `/items` — same paths as laravel-101 / fastAPI-101 so SPA clients can swap backends by port.

---

## Services (thin controllers)

**What they are:** Business logic outside HTTP — Laravel `app/Services` or actions extracted from fat controllers.

| Concern | Lives in |
|---------|----------|
| HTTP status, JSON, `require_auth()` | `app/blueprints/` |
| SQL, uniqueness, “category in use” | `app/services/` |
| `{ detail, code }` mapping | `app/exceptions.py` + error handlers |

Controllers stay thin: validate → call service → return JSON. Domain failures raise `DomainError` subclasses (`ItemNotFoundError`, `CategoryNameExistsError`, …) and become:

```json
{ "detail": "Item not found", "code": "ITEM_NOT_FOUND" }
```

Same contract as laravel-101 / fastAPI-101 so clients ([react-101](https://github.com/iammikek/react-101), etc.) can switch ports without rewriting error handling.

---

## Validation (Form Requests)

**Laravel:** `$request->validate([...])` or Form Request classes with messages like *“The name field is required.”*

**flask-101:** `validators.py` uses the same message style. Blueprints call `validate_or_raise(data, rules)` before services. Failures become **422** with `{ "detail": "..." }`.

| Laravel rule | Example here |
|--------------|--------------|
| `required\|email\|min:5` | Register email |
| `required\|string\|min:8` | Password |
| `numeric\|gt:0` | Item price |
| `integer\|min:1\|max:100` | `limit` query param |

Unlike FastAPI/Pydantic, validation is **explicit** in the blueprint (closer to Laravel Form Requests than magic type hints). That is intentional for learning: you see every check.

---

## JWT authentication (Sanctum)

This is the Sanctum / `auth:api` story: register a user, exchange credentials for a Bearer JWT, protect writes.

| Laravel | flask-101 |
|---------|-----------|
| `User` + `Hash::make()` | `users` table + `bcrypt` in `security.py` |
| `Auth::attempt()` | `UserService.authenticate` |
| Sanctum / jwt-auth | PyJWT HS256 (`JWT_SECRET`) |
| `Authorization: Bearer {token}` | Same header |
| `auth:sanctum` on route group | `require_auth()` at the start of write handlers |
| `$request->user()` | Return value of `require_auth()` / `g.current_user` |

### Try it with curl

```bash
# Register
curl -X POST http://localhost:8011/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com","password":"password123"}'

# Login (form-urlencoded; username = email — same as FastAPI OAuth2 style)
curl -X POST http://localhost:8011/auth/login \
  -d "username=you@example.com&password=password123"

# Create item with token
curl -X POST http://localhost:8011/items \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"name":"Widget","price":9.99}'
```

| Method | Path | Auth |
|--------|------|------|
| POST | `/auth/register` | Public |
| POST | `/auth/login` | Public (form or JSON) |
| GET | `/auth/me` | JWT |
| GET | `/categories`, `/items`, stats | Public |
| POST / PATCH / DELETE | categories & items | JWT |

---

## Database & schema

**Laravel:** migrations + Eloquent.  
**flask-101:** `init_db()` in `app/db.py` applies DDL on startup (fine for a learning SQLite app). Reference DDL also lives in `database/schema.sql`.

| Table | Role |
|-------|------|
| `users` | Auth (email + password hash) |
| `categories` | Unique name; delete blocked if items reference it (**409** `CATEGORY_IN_USE`) |
| `items` | Price stored as text; optional `category_id` FK |

**List filters** on `GET /items` (Laravel query scopes / `when()`):

| Param | Example |
|-------|---------|
| `skip` / `limit` | `?skip=0&limit=10` |
| `min_price` / `max_price` | `?min_price=10&max_price=25` |
| `category_id` | `?category_id=2` |
| `name_contains` | `?name_contains=widget` |

**Pagination envelope** (Laravel `paginate()` simplified):

```json
{
  "items": [ ... ],
  "total": 42,
  "skip": 0,
  "limit": 10
}
```

---

## Feature tests (PHPUnit / Pest)

**What you'll use:**

| Tool | Purpose |
|------|---------|
| `pytest` | Discovers `test_*.py` / `test_*` functions |
| Flask `test_client()` | In-process HTTP (like `$this->getJson()`) — no port bind |
| `tests/conftest.py` | Fresh SQLite test DB + `auth_headers` fixture |

Run:

```bash
make test
# pytest tests/ -v
```

**19 tests** cover health, auth, categories, item list/pagination/validation, create/delete, stats, and filters — same behavioural surface as express-101 / nest-101 / geblang-101.

Example pattern:

```python
def test_me_requires_auth(client, auth_headers):
    assert client.get("/auth/me").status_code == 401
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["email"] == "test@example.com"
```

The `auth_headers` fixture registers, logs in with form data, and returns `{"Authorization": "Bearer ..."}` — same flow as Sanctum token tests in Laravel.

---

## Docker & CI

| Piece | Role |
|-------|------|
| `Dockerfile` | Python image, install deps, run gunicorn/app |
| `docker-compose.yml` | Port **8011**, env from `.env` |
| `.github/workflows/ci.yml` | `pytest` + `ruff check` + Docker image build |

**Laravel parallel:** “Dockerfile + GitHub Actions green on every push,” same idea as laravel-101’s CI.

Lint locally before push:

```bash
ruff check app tests
pytest tests/ -v
```

---

## Laravel → Flask Mapping

| Laravel | flask-101 |
|---------|-----------|
| `artisan serve` | `make serve` / `python run.py` |
| `routes/api.php` + Controllers | Blueprints in `app/blueprints/` |
| `middleware('auth:sanctum')` | `require_auth()` |
| `$request->user()` | `require_auth()` return value |
| Form Requests | `validators.py` |
| API Resources | `serializers.py` |
| Eloquent | `sqlite3` + services |
| `paginate()` | `{ items, total, skip, limit }` |
| `abort(404)` / custom exceptions | `DomainError` → `{ detail, code }` |
| `Hash` / JWT package | `bcrypt` / `PyJWT` |
| PHPUnit / Pest feature tests | `pytest` + `test_client` |
| `composer.json` | `requirements.txt` |
| `.env` | `.env` / `config.py` (`PORT`, `JWT_SECRET`, …) |
| Service providers | `create_app()` factory |

---

## Flask vs FastAPI for Laravel folks

| Topic | flask-101 | fastAPI-101 |
|-------|-----------|-------------|
| Port | **8011** | **8000** |
| Style | Explicit blueprints + validators | Type hints + Pydantic |
| Docs UI | None built-in | `/docs` SwaggerUI |
| Async | Sync WSGI (simple mental model) | ASGI / async-ready |
| ORM | Raw `sqlite3` | SQLAlchemy + Alembic |
| Closest Laravel feel | Form Request–style explicit rules | Form Request via Pydantic `Field` |

**When to open this repo:** you want to see every line of routing, validation, and SQL without framework magic.  
**When to open fastAPI-101:** you want OpenAPI, typed schemas, and the “production Python API” default.  
**When to open django-101:** you want admin + `/shop` monolith parity with laravel-101.

---

## Quick Reference

| Goal | Command |
|------|---------|
| Copy env | `cp .env.example .env` |
| Create venv | `python3 -m venv .venv && source .venv/bin/activate` |
| Install | `pip install -r requirements-dev.txt` |
| Start app (Docker) | `docker compose up --build` |
| Start app (local) | `make serve` → http://127.0.0.1:8011 |
| Stop Docker | `docker compose down` |
| Port 8011 in use | Stop the other process / compose stack |
| Run tests | `make test` / `pytest tests/ -v` |
| Lint | `ruff check app tests` |
| Apply schema manually | `make migrate` |
| View CI runs | GitHub → Actions |

---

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
| [sinatra-101](https://github.com/iammikek/sinatra-101)           | 8015  | API-only | Sinatra, RSpec               |
\* go-101 also uses port 8000 — run one backend at a time, or change port in config.

### Other clients

| Repo | Platform | Stack |
|------|----------|-------|
| [flutter-101](https://github.com/iammikek/flutter-101) | Mobile / desktop | Flutter (iOS, macOS, Android) |
| [react-101](https://github.com/iammikek/react-101) | Web browser | React 19, Vite, Vitest |
| [vue-101](https://github.com/iammikek/vue-101) | Web browser | Vue 3, Vite, Pinia |
| [alpine-101](https://github.com/iammikek/alpine-101) | Web browser | Alpine.js, Vite, Vitest |

### Suggested pairing

- **Laravel → Flask path:** [laravel-101](https://github.com/iammikek/laravel-101) (8003) → flask-101 (8011) with the mapping table above
- **Compare Python APIs:** [fastAPI-101](https://github.com/iammikek/fastAPI-101) (8000) vs flask-101 (8011) vs [django-101](https://github.com/iammikek/django-101) (8001 monolith)
- **Compare minimal API-only backends:** [express-101](https://github.com/iammikek/express-101) (8007) or [nest-101](https://github.com/iammikek/nest-101) (8006) + flask-101
- **Pair with a client:** [react-101](https://github.com/iammikek/react-101), [vue-101](https://github.com/iammikek/vue-101), [alpine-101](https://github.com/iammikek/alpine-101), or [flutter-101](https://github.com/iammikek/flutter-101)

Catalogue: [automica.io/learning-101](https://automica.io/learning-101.html)
