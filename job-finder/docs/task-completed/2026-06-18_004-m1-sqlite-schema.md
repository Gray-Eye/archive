# 1-line: Implemented M1 — SQLite schema with 3 tables (raw_offers, offers, applied) + Alembic migrations

## Task
M1: SQLite Schema (3 Tables)

## What Was Done

### Files Created
- `src/db/__init__.py` — module exports (metadata, get_db, get_db_path, init_db)
- `src/db/schema.py` — SQLAlchemy Core table definitions:
  - **raw_offers:** id, source_url (UNIQUE), board, raw_html, raw_text, scraped_at, status
  - **offers:** id, raw_id (FK→raw_offers), title, company, location, salary_min/max, currency, description_clean, skills (JSON), preferred_skills (JSON), seniority, employment_type, embedding (BLOB), features (JSON), score, tfidf_score, created_at
  - **applied:** id, offer_id (FK→offers), cv_variant, cover_letter_path, match_score, tfidf_score, applied_at, status, outcome
- `src/db/connection.py` — connection manager with:
  - SQLite WAL mode (concurrent read/write safety)
  - `PRAGMA foreign_keys=ON` (referential integrity)
  - `PRAGMA busy_timeout=5000` (no immediate lock errors)
  - `init_db()` — creates parent dirs + tables
  - `get_db()` — context manager for safe transactions
  - `pathlib.Path` throughout (no hardcoded separators)
- `src/db/migrations/env.py` — Alembic env configured with `get_db_path()` from our module
- `alembic.ini` — configured for project

### Migration
- Initial migration `88cb5b7357d1` generated and stamped
- DB path: `~/.job-finder/job-finder.db`
- Verified: insert → read → delete round-trip works

## Key Decisions
| Decision | Choice | Rationale |
|----------|--------|-----------|
| DB path | `~/.job-finder/job-finder.db` | User home, not project dir. Survives git clean. |
| Engine | SQLAlchemy Core (not ORM) | Lighter than ORM. Full control over queries. |
| Migrations | Alembic autogenerate | Schema evolution from day 1. |
| Embedding storage | BLOB (numpy bytes) | Direct pickling to/from FAISS-compatible format. |

## Changed Files
- `src/db/__init__.py` — new
- `src/db/schema.py` — new
- `src/db/connection.py` — new
- `src/db/migrations/env.py` — new
- `src/db/migrations/versions/88cb5b7357d1_create_raw_offers_offers_applied_tables.py` — new
- `alembic.ini` — new
- `requirements.txt` — updated with real deps
- `Next_build.md` — M1 marked complete

## Next
M2: Config & bootstrap CLI (config model, init command, .env template)
