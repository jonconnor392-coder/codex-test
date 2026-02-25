# codex-test

## Current prototype

This repository now contains a minimal DB-first review loop prototype:

- SQLite-backed review items and review history (`app/db.py`).
- SM-2 style scheduling (`app/srs.py`).
- Service layer for due reviews and completion (`app/review_service.py`).
- FastAPI endpoints:
  - `GET /health`
  - `POST /reviews/seed`
  - `POST /reviews/due`
  - `POST /reviews/complete`

## Local run

```bash
python -m uvicorn app.main:app --reload
```

## Example flow

1. Seed a review item (`/reviews/seed`).
2. Fetch due items (`/reviews/due`).
3. Complete a review with quality 0..5 (`/reviews/complete`).
