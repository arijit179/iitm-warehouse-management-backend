# Warehouse Management API

Django REST Framework backend for the warehouse take-home. Primary product documentation lives in the UI repository: see `../ui/README.md`, `../ui/DESIGN.md`, and `../ui/AI_USAGE.md`.

## Runtime

- Python 3.10, 3.11, or 3.12
- SQLite for local evaluation (`SQLITE_PATH` when provided)

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Unix: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000 --noreload
```

Health check: `GET /health/` (unauthenticated).

## Environment

| Variable | Purpose |
| --- | --- |
| `SQLITE_PATH` | SQLite file path. Default `db.sqlite3` in this directory. |
| `DJANGO_SECRET_KEY` | Django secret. |
| `DJANGO_DEBUG` | `true`/`false`. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts. |
| `CORS_ALLOWED_ORIGINS` | Comma-separated UI origins. |
| `EVAL_ADMIN_USERNAME` / `EVAL_ADMIN_PASSWORD` | Demo admin. |
| `EVAL_AUDITOR_USERNAME` / `EVAL_AUDITOR_PASSWORD` | Demo auditor. |
| `EVAL_TECHNICIAN_USERNAME` / `EVAL_TECHNICIAN_PASSWORD` | Demo technician. |

`seed_demo` is idempotent: it creates or updates the three demo accounts, ensures the 5×5 grid and shuttle exist, and only inserts sample pallets when no in-stock pallets are present. It does not delete non-demo users or extra stock.

Demo usernames: `demo_admin`, `demo_auditor`, `demo_technician`. Passwords come from the `EVAL_*` variables. Do not commit hosted passwords.

## Hosted vs local

Local evaluation uses SQLite. A hosted API may use the same SQLite file on a persistent disk or another relational database by changing `DATABASES` in settings. This codebase ships SQLite-only so `python manage.py migrate --noinput` works as specified.
