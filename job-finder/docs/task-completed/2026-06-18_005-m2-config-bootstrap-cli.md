# 1-line: Implemented M2 — Config model (pydantic-settings) + Bootstrap CLI (typer) + 24 passing tests

## Task
M2: Config & Bootstrap CLI

## What Was Done

### Files Created
- `src/config.py` — `Settings(BaseSettings)`:
  - `ollama_url` (default: `http://localhost:11434`), validated non-empty
  - `ollama_model` (default: `gemma3:4b`), validated non-empty
  - `data_dir` (default: `~/.job-finder`), overridable via `JOB_FINDER_DATA_DIR` env
  - `embedding_dim` (default: 384)
  - `board_credentials` — parsed from `BOARD_{NAME}_{FIELD}` env vars (e.g. `BOARD_LINKEDIN_USERNAME`)
  - `db_path` — computed property from `data_dir / "job-finder.db"`
  - Reads `.env` file, uses `pydantic-settings` with `populate_by_name=True`, `extra="ignore"`
- `src/cli/__init__.py` — Typer app:
  - `init` command: creates data dir, writes `.env.template`, runs `init_db()`, prints config summary
  - `config` command: displays current settings as Rich table
  - `--version` / `-V` flag
  - Entry point: `job-finder` via `pyproject.toml`
- `tests/test_config.py` — 17 tests covering defaults, env overrides, board credentials, validation
- `tests/test_cli.py` — 7 tests covering init, version, help, idempotency
- `tests/conftest.py` — fixtures: `clear_env`, `temp_data_dir`, `sample_env_file`
- `pyproject.toml` — build config, pytest config, coverage config
- `.env.template` — reference template with all supported env vars

### Modified Files
- `requirements.txt` — added `pydantic-settings`, `pytest`, `pytest-cov`, `pytest-mock`
- `Next_build.md` — M2 marked complete

### TDD Results
| Phase | Result |
|-------|--------|
| RED | 24/24 failed (ModuleNotFoundError — expected) |
| GREEN | 24/24 passed |
| Coverage | config: 100%, CLI: 91%, db: ~80% |

## Key Decisions
| Decision | Choice | Rationale |
|----------|--------|-----------|
| Config framework | pydantic-settings | Type-safe, env file support, auto-validation |
| CLI framework | Typer + Rich | Modern, well-typed, built-in help/version |
| Board credentials | `BOARD_{NAME}_{FIELD}` env vars | Simple, no YAML config needed; extends to new boards |
| Data dir override | `JOB_FINDER_DATA_DIR` env var | Allows testing with temp dirs |
| DB path | Computed property, not stored in DB | Always derived from `data_dir`, no sync issues |

## Changed Files
- `src/config.py` — new
- `src/cli/__init__.py` — new
- `tests/` — new (conftest.py, test_config.py, test_cli.py)
- `pyproject.toml` — new
- `.env.template` — new
- `requirements.txt` — updated
- `Next_build.md` — M2 ✅

## Next
M3: Local model integration (Ollama client, FAISS wrapper, miniLM embedding fallback)
