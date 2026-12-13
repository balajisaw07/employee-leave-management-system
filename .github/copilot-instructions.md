# Project Instructions

- This workspace implements a two-app Flask Employee Leave Management System.
- Keep API authorization and ownership checks authoritative in `api_app/app/routes`.
- Keep API and client session/JWT concerns separate.
- Use isolated pytest fixtures and never test against development or production databases.
- Run root tests with `pytest -q`.
- Do not commit `.venv`, SQLite databases, secrets, tokens, or log files.
