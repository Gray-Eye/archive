# M2 Plan: Config & Bootstrap CLI

## Scope

Build the configuration layer and CLI entry point for job-finder.

## Files

| File | Purpose |
|------|---------|
| `src/config.py` | `Settings(BaseSettings)` — pydantic-settings, env file, board credentials |
| `src/cli/__init__.py` | Typer CLI — `init`, `config`, `--version` |
| `.env.template` | Reference env var template |
| `pyproject.toml` | Build config, entry point, pytest config |
| `tests/test_config.py` | 17 tests |
| `tests/test_cli.py` | 7 tests |
| `tests/conftest.py` | Fixtures |

## Architecture

```
.env ──► Settings ──► CLI commands
  │           │
  │           ├── ollama_url: str
  │           ├── ollama_model: str
  │           ├── data_dir: Path        ← JOB_FINDER_DATA_DIR override
  │           ├── db_path: Path         ← computed from data_dir
  │           ├── embedding_dim: int
  │           └── board_credentials     ← BOARD_{NAME}_{FIELD} env vars
  │
  ├── init ──► create data_dir
  │          ├── write .env.template
  │          └── init_db() → alembic upgrade head
  │
  └── config ──► print Rich table of settings (passwords masked)
```

## Key Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Config framework | pydantic-settings | Type-safe, env file, auto-validation |
| CLI framework | Typer + Rich | Modern, typed, built-in help |
| Board credentials | `BOARD_{NAME}_{FIELD}` env vars | Extensible, no YAML |
| DB path derivation | Computed from `data_dir` | Always consistent |
| Immutability | `frozen=True` | Project rule, enables hashability |

## Dependencies

- `pydantic-settings` (config)
- `typer` + `rich` (CLI)
- `pytest` + `pytest-cov` + `pytest-mock` (testing)

## Verification

- [x] `pytest tests/ -v` — 24/24 pass
- [x] Coverage: config 100%, CLI 83%
- [x] Manual: `job-finder init` creates dir + .env.template + DB
- [x] Manual: `job-finder config` shows settings with passwords masked
- [x] Manual: `job-finder --version` shows version
