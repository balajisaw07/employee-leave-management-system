# Employee Leave Management System

[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-black)](https://flask.palletsprojects.com/)
[![Tests](https://img.shields.io/badge/pytest-20%20passing-success)](#tests)
[![License](https://img.shields.io/badge/license-Academic-informational)](#)

A complete two-application Flask system for submitting, reviewing and managing employee leave requests.

**GitHub Repository:** https://github.com/balajisaw07/employee-leave-management-system

## Applications

| Application | Address | Responsibility |
|---|---|---|
| Flask REST API | `http://127.0.0.1:5001` | JWT authentication, database, authorization, caching and business rules |
| Flask Client | `http://127.0.0.1:5000` | Login, sessions, Bootstrap UI and jQuery AJAX proxy |

```mermaid
flowchart LR
    Browser -->|jQuery AJAX + CSRF| Client[Flask Client]
    Client -->|Server-side API request + JWT| API[Flask REST API]
    API -->|SQLAlchemy| SQLite[(SQLite Database)]
```

## Screenshots

### Login

![Login page](docs/screenshots/login.png)

### Employee dashboard

![Employee dashboard](docs/screenshots/employee-dashboard.png)

### Leave request form

![Leave request form](docs/screenshots/leave-request-modal.png)

### Admin dashboard

![Admin dashboard](docs/screenshots/admin-dashboard.png)

## Features

- Separate Employee and Admin roles
- Secure password hashing with Werkzeug
- JWT-protected REST API
- Server-side Flask client sessions
- Employee-owned leave request CRUD
- Admin filtering and approve/reject decisions
- Pending-only edits and cancellations
- 60-second role-scoped cache with mutation invalidation
- CSRF-protected state-changing client requests
- Rotating structured server logs
- 20 isolated pytest cases

## Project structure

```text
leave_management/
├── api_app/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── models.py
│   │   └── routes/
│   │       ├── auth.py
│   │       └── leaves.py
│   ├── services/
│   ├── utils/
│   ├── tests/
│   ├── run.py
│   ├── seed.py
│   └── requirements.txt
├── client_app/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── routes.py
│   ├── templates/
│   ├── static/
│   ├── tests/
│   ├── run.py
│   └── requirements.txt
├── docs/screenshots/
├── README.md
└── .gitignore
```

## Prerequisites

- Python 3.10 or newer
- Linux, macOS or Windows
- `pip` and `venv`
- Two terminal windows

## Installation

```bash
cd leave-management-system
python3 -m venv api_app/.venv
source api_app/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r api_app/requirements.txt
python -m pip install -r client_app/requirements.txt
```

Windows PowerShell:

```powershell
python -m venv api_app\.venv
api_app\.venv\Scripts\Activate.ps1
python -m pip install -r api_app\requirements.txt
python -m pip install -r client_app\requirements.txt
```

## Environment variables

Copy the examples and replace placeholders:

```bash
cp api_app/.env.example api_app/.env
cp client_app/.env.example client_app/.env
```

Linux/macOS exports:

```bash
export SECRET_KEY='replace-with-a-random-secret'
export JWT_SECRET_KEY='replace-with-a-random-jwt-secret'
export CLIENT_SECRET_KEY='replace-with-a-random-client-secret'
export API_BASE_URL='http://127.0.0.1:5001'
```

For Windows PowerShell:

```powershell
$env:SECRET_KEY='replace-with-a-random-secret'
$env:JWT_SECRET_KEY='replace-with-a-random-jwt-secret'
$env:CLIENT_SECRET_KEY='replace-with-a-random-client-secret'
$env:API_BASE_URL='http://127.0.0.1:5001'
```

Keep `.env` files and real credentials outside Git.

## Database setup and seeding

Seed the database and create demo accounts:

```bash
export ADMIN_EMAIL='admin@example.com'
export ADMIN_PASSWORD='choose-a-strong-admin-password'
export EMPLOYEE_EMAIL='employee@example.com'
export EMPLOYEE_PASSWORD='choose-a-strong-employee-password'
python -m api_app.seed
```

The seeder creates the SQLite database and two accounts.

Local demonstration accounts:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@example.com` | `Local-Admin-Change-Me-123!` |
| Employee | `employee@example.com` | `Local-Employee-Change-Me-123!` |

Change demo passwords before production use.

## Run locally

Terminal 1 - API:

```bash
source api_app/.venv/bin/activate
python -m api_app.run
```

Terminal 2 - Client:

```bash
source api_app/.venv/bin/activate
python -m client_app.run
```

Open **http://127.0.0.1:5000/login**.

> HTTP is suitable only for local classroom development. Use HTTPS and `SESSION_COOKIE_SECURE=1` in deployment.

## Employee workflow

1. Sign in with the Employee account.
2. Select **New request**.
3. Enter leave type, dates and reason.
4. Submit through jQuery AJAX.
5. Edit or cancel only while the request is `Pending`.
6. Logout to clear the server-side session.

## Admin workflow

1. Sign in with the Admin account.
2. View all employee requests.
3. Filter by status.
4. Select **Approve** or **Reject**.
5. Add an optional administrator comment in the modal.
6. Verify the status and comment update through AJAX.

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | Authenticate and issue JWT |
| GET | `/api/auth/me` | Return authenticated user |
| GET | `/api/leaves` | List role-scoped requests |
| POST | `/api/leaves` | Create Employee request |
| GET | `/api/leaves/{id}` | Get owned/Admin-visible request |
| PUT/PATCH | `/api/leaves/{id}` | Update Pending owned request |
| DELETE | `/api/leaves/{id}` | Cancel Pending owned request |
| PATCH | `/api/leaves/{id}/decision` | Approve/reject Pending request |

## Caching and invalidation

- Uses Flask-Caching `SimpleCache`.
- Cached list TTL: 60 seconds.
- Employee cache keys include role and Employee ID.
- Admin cache keys include role and request filter scope.
- Create, update, delete and decision operations clear cached reads.

Demo: load a list, create or decide a request, then load the list again and verify fresh database data appears.

## Logging

- API log: `logs/api.log`
- Client log: `logs/client.log`
- Rotating file size: 1 MB
- Backup files: 3
- Logs authentication, authorization, mutations and lifecycle events.
- Passwords, hashes, JWTs, session cookies and secret keys are never logged.

## Tests

Run the complete isolated suite:

```bash
source api_app/.venv/bin/activate
pytest -v
```

Run concise output:

```bash
pytest -q
```

Tests use an isolated in-memory SQLite database and cover:

- Valid and invalid authentication
- Employee and Admin roles
- Request ownership
- CRUD and date validation
- Status manipulation attempts
- Admin decisions
- Cache invalidation
- Protected client routes
- Logout session clearing

## Submission evidence

- Automated tests: 20 passing
- Screenshots: Login, Employee, leave form and Admin views
- API and client run on separate ports
- JWT and access token kept out of browser JavaScript
- API-side authorization remains authoritative
