# 1-line: M11 — Docs automation scripts: src/docgen.py, 3 CLI scripts, 10 tests, 134/134 full regression GREEN, 93% coverage.

## Changes

### Created
- `src/docgen.py` — 3 core functions + helpers: `write_plan()`, `write_task_log()`, `write_code_review()`. All with `--dry-run` support and auto-counter for task logs.
- `scripts/write-plan.py` — CLI for milestone plan generation
- `scripts/write-task-log.py` — CLI for task completion logs with auto-increment
- `scripts/write-code-review.py` — CLI for code review documents from structured input
- `tests/test_docgen.py` — 10 tests covering all functions, dry-run, counter logic, naming

### Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Architecture | Core in src/docgen.py, thin CLI scripts | Testable core, separate CLI concern |
| Dry-run | Print to stdout | Simple, no temp files needed |
| Auto-counter | Scan existing logs for today's max | No state file, always correct |
| Slug format | Lowercase, hyphenated, stripped | URL-safe, readable filenames |

## Test Results
- 10 new tests, all GREEN
- Full regression: 134/134 pass
- Coverage: docgen.py 100%, overall 93%
