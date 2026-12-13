# Employee Leave Management System

A runnable two-app Flask assignment implementation:

- API: `http://127.0.0.1:5001`
- Client: `http://127.0.0.1:5000`
- Database: SQLite in development
- Cache: Flask-Caching `SimpleCache`, 60-second TTL

## Project structure

```text
api_app/       REST API, SQLAlchemy models, JWT auth, cache, tests
client_app/    Browser UI, server-side sessions, AJAX proxy, tests
pytest.ini     Root pytest configuration
```

## Prerequisites

- Python 3.10+
- Linux/macOS or Windows
- A virtual environment

## Setup

From the repository root:

```bash
source api_app/.venv/bin/activate
python -m pip install -r api_app/requirements.txt
python -m pip install -r client_app/requirements.txt
```

The API virtual environment is already created at `api_app/.venv`. To create it again:

```bash
python3 -m venv api_app/.venv
source api_app/.venv/bin/activate
python -m pip install -r api_app/requirements.txt
python -m pip install -r client_app/requirements.txt
```

Copy the environment examples and replace all placeholder values:

```bash
cp api_app/.env.example api_app/.env
cp client_app/.env.example client_app/.env
```

The apps read environment variables directly. Values shown in `.env.example` are placeholders; loading dotenv requires exporting the values or using a launcher that loads files.

Important environment variables:

- `SECRET_KEY`: API Flask secret
- `JWT_SECRET_KEY`: JWT signing secret
- `DATABASE_URL`: defaults to SQLite
- `JWT_ACCESS_TOKEN_EXPIRES`: seconds, default 3600
- `CLIENT_SECRET_KEY`: client session secret
- `API_BASE_URL`: API URL, default `http://127.0.0.1:5001`
- `COOKIE_SECURE`: `1` only for HTTPS
- `ADMIN_EMAIL`, `ADMIN_PASSWORD`: seed variables
- `EMPLOYEE_EMAIL`, `EMPLOYEE_PASSWORD`: optional employee seed variables

## Database and seed account

Start from the repository root with environment variables set:

```bash
export ADMIN_PASSWORD='choose-a-strong-local-password'
export EMPLOYEE_PASSWORD='choose-a-strong-local-password'
python -m api_app.seed
```

Set `ADMIN_EMAIL` and `EMPLOYEE_EMAIL` as needed before running the seed. Do not commit real credentials.

The seed creates both SQLAlchemy tables and creates or updates the configured Admin and Employee accounts.

## Run locally

Terminal 1:

```bash
source api_app/.venv/bin/activate
python -m api_app.run
```

Terminal 2:

```bash
source api_app/.venv/bin/activate
python -m client_app.run
```

Open `http://127.0.0.1:5000`. Login using environment-provided seed credentials. HTTPS and Secure cookies are required for deployment; HTTP is development-only.

## REST endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | Login and receive JWT |
| GET | `/api/auth/me` | Return current user |
| GET | `/api/leaves` | Role-scoped list with optional status/employee filters |
| POST | `/api/leaves` | Employee creates request |
| GET | `/api/leaves/{id}` | Get owned/Admin-visible request |
| PUT/PATCH | `/api/leaves/{id}` | Employee edits Pending request |
| DELETE | `/api/leaves/{id}` | Employee cancels Pending request |
| PATCH | `/api/leaves/{id}/decision` | Admin approves/rejects Pending request |

## Caching demonstration

Employee and Admin list keys include role and user scope. Employee lists have a 60-second TTL. `POST`, update, delete, and decision mutations call `cache.clear()`, and the next read returns database-fresh data.

Verify:

1. Login and load the dashboard.
2. Observe the first list read.
3. Create or decide a request.
4. Refresh; the mutation invalidates cached list data and the UI receives the updated list.

## Logging

API logs use a rotating `logs/api.log`. Client logs use `logs/client.log`. Files retain 3 backups at 1 MB each. Passwords, password hashes, JWTs, session cookies, and secret keys are not logged.

## Tests

Run all API and client tests from the repository root:

```bash
source api_app/.venv/bin/activate
pytest -v
```

Run concise output:

```bash
pytest -q
```

Tests use in-memory SQLite and isolated Flask configurations. The 20-case suite covers authentication, CRUD, validation, ownership, RBAC, decisions, caching, protected client routes, and logout.

## Security notes

- Passwords use Werkzeug password hashes.
- API authorization is enforced independently of client buttons.
- JWT is stored only in the client server-side Flask session.
- jQuery AJAX includes the Flask-WTF CSRF token.
- Client and API are separate processes.
- CORS is not enabled; the client proxies API requests server-side.
