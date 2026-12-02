# Code Review: M2 — Config & Bootstrap CLI

**Date:** 2026-06-18
**Reviewer:** code-reviewer agent
**Status:** CHANGES REQUESTED → FIXED

## Files Reviewed

| File | Lines | Purpose |
|------|-------|---------|
| `src/config.py` | 59 | Settings model (pydantic-settings) |
| `src/cli/__init__.py` | 97 | Typer CLI app with init/config commands |
| `tests/conftest.py` | 38 | pytest fixtures (clear_env, temp_data_dir, sample_env_file) |
| `tests/test_config.py` | 127 | 17 config tests |
| `tests/test_cli.py` | 64 | 7 CLI tests |
| `.env.template` | 15 | Env var template |
| `src/db/connection.py` | 51 | DB init context |
| `pyproject.toml` | 19 | Build config |

## CRITICAL (2) — All Fixed

### C1: Board passwords leaked in config output

**File:** `src/cli/__init__.py:91-99`

The `_print_config_table` function printed full credential key-value pairs to the console, exposing passwords in plaintext.

**Fix:** Masked `password`, `token`, `secret`, `api_key` fields with `"****"`.

### C2: Platform-incompatible test assertion

**File:** `tests/test_cli.py:30-36`

`expected = str(temp_data_dir / "job-finder.db").replace("/", "\\")` — wrong on Windows (no-op) and broken on Linux (introduces backslashes).

**Fix:** Replaced with case-insensitive `lower()` comparison.

## HIGH (4) — All Fixed

### H1: Mutable Settings model

**File:** `src/config.py:21-27`

`Settings` model was mutable, violating project immutability rule ("No mutation — create new objects, never modify in place").

**Fix:** Added `frozen=True` to `model_config`.

### H2: `init()` uses hardcoded DB path

**Files:** `src/cli/__init__.py:47`, `src/db/connection.py:10-11`

CLI `init` command called `init_db()` without arguments, which defaults to `DEFAULT_DB_PATH` even when `JOB_FINDER_DATA_DIR` is customized.

**Fix:** Changed to `init_db(db_path)` passing the settings-derived path.

### H3: Wrong type annotation

**File:** `src/cli/__init__.py:63`

`def _write_env_template(data_dir: str)` — `str / str` is a TypeError at runtime when `data_dir` is a `Path`.

**Fix:** Changed to `data_dir: Path`, added `from pathlib import Path`.

### H4: Test env isolation — no teardown

**File:** `tests/conftest.py:7-21`

`clear_env` fixture popped env vars before each test but didn't restore them after. In parallel test mode, this creates race conditions.

**Fix:** Save and restore env vars with proper teardown.

## MEDIUM (8) — Consider for Future

| # | Issue | File | Recommendation |
|---|-------|------|---------------|
| M1 | No validation for `embedding_dim` | `config.py:37` | Add `@field_validator` to reject 0/negative |
| M2 | No URL format validation for `ollama_url` | `config.py:47-52` | Validate scheme is http/https, netloc non-empty |
| M3 | No test for `config` command | `tests/test_cli.py` | Add tests verifying masked passwords in output |
| M4 | `_parse_board_credentials` runs O(n) env scan | `config.py:8-18` | Cache with `lru_cache` or `computed_field` |
| M5 | `clear_env` cleans nonexistent key | `conftest.py:11` | Remove `JOB_FINDER_DB_PATH` (no such field) |
| M6 | `test_version_flag` doesn't verify content | `test_cli.py:49-54` | Assert `"0.1.0" in result.stdout` |
| M7 | No test for empty board credentials edge case | `test_config.py:82-86` | Test where BOARD_* env vars are empty strings |
| M8 | Template content duplicated in CLI | `src/cli/__init__.py:63-79` | Extract `ENV_TEMPLATE` as module-level constant |

## Overall

**Verdict:** APPROVED (after fixes). All CRITICAL and HIGH issues resolved. M2 implementation is clean, well-tested, and follows project conventions.
