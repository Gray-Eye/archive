# Multi-Repo Restructure Plan

**Date:** 2026-06-16
**Status:** Approved — ready to execute

## Goal

Restructure superclean from a single-repo layout to a multi-repo cleaning factory.
Establishes conventions for pulling, cleaning, testing, and documenting multiple
GitHub repos under a shared pipeline.

## Target Structure

```
superclean/
├── AGENTS.md
├── Next_build.md
├── opencode.jsonc
├── .opencode/
├── repos/                      # All pulled repos (one subdirectory each)
│   └── credit_scoring/         # Moved from root → repos/
│       ├── src/                # Cleaned source
│       ├── tests/
│       ├── docs/
│       ├── v1/                 # Original archive
│       └── pipeline/           # Upgrade tools (cleaning_report.py etc.)
├── pipeline/                   # Shared cleaning engine (merged from src/ + scripts/)
│   ├── pull-repo.py
│   ├── clean.py
│   └── templates/
├── docs/
│   ├── plans/                  # Active implementation plans
│   ├── archive/                # Completed / one-time plans
│   └── *.md                    # Inventory, hosting, guides
├── task-completed/             # Session logs (chronological)
└── tests/                      # Pipeline tests only
```

## Execution Steps

### Phase 1 — Folder restructure
1. `mkdir repos/`
2. `git mv credit_scoring/ repos/credit_scoring/`
3. `mkdir pipeline/`
4. `git mv scripts/pull-and-clean.py pipeline/`
5. `rmdir scripts/` (if empty after move)
6. `mkdir docs/archive/`
7. Remove or repurpose `src/` and `tests/` root shells

### Phase 2 — Update docs
8. Rewrite `AGENTS.md` structure map + add repo lifecycle section
9. Update `Next_build.md` — mark restructure tasks done, keep M1b + M2 queue
10. Verify no dangling cross-refs in AGENTS.md, Next_build.md, Next_build_go_status.md

### Phase 3 — Commit
11. `git add` all changes
12. `git commit -m "refactor: multi-repo foundation — repos/, pipeline/, docs/archive/"`
13. Write `task-completed/` entry

## Repo Lifecycle (every repo goes through this)

```
Pull → Scan → Clean → Test → Document → Report → Archive
```

| Step | Output |
|------|--------|
| Pull | Clone into `repos/<name>/`, create `v1/` snapshot |
| Scan | File inventory, hardcoded paths, duplicates, binary artifacts |
| Clean | Restructure code, remove hardcoded paths, add types/docs |
| Test | Minimum 3 test files, runnable test suite |
| Document | Repo-specific `docs/README.md`, update `docs/inventory.md` |
| Report | Generate cleaning_report.md with before/after metrics |
| Archive | Move to `docs/archive/` if one-time; keep alive if active |

## Decisions

- `credit_scoring` keeps its own `.git/` history (nested repo preserved)
- `src/` and `tests/` at root are repurposed as pipeline code locations
- Each repo gets its own `src/` and `tests/` inside `repos/<name>/`
- Task logs stay chronological at `task-completed/` root (not per-repo)
