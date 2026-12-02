# 1-line: Restructured superclean to multi-repo factory — repos/, pipeline/, docs/archive/, new AGENTS.md

**Date:** 2026-06-16
**Task:** Multi-repo restructure (prerequisite before pulling next repo)

## State before

- credit_scoring/ at root with clutter (png, pdf, empty dirs), nested .git/
- scripts/ dir with single file + __pycache__
- src/ and tests/ at root as empty shells (README only)
- AGENTS.md said "Needs to be re written"
- No shared pipeline engine or per-repo template
- Raw feedback notes duplicated in Next_build.md

## Changes

### AGENTS.md — rewritten
- New **Project Structure** section with repos/, pipeline/, docs/archive/ layout
- New **Purpose: Multi-Repo Cleaning Factory** with lifecycle table (Pull→Scan→Clean→Test→Document→Report)
- New **Directory Roles** table for agent self-navigation
- Removed "Needs to be re written" note and old structure map

### Folder moves
- `credit_scoring/` → `repos/credit_scoring/` (nested .git/ preserved as gitlink)
- `scripts/pull-and-clean.py` → `pipeline/pull-and-clean.py`
- `scripts/` deleted (was: pull-and-clean.py + __pycache__)
- `docs/archive/` created for completed/one-time plans
- `docs/plans/` populated with milestone-1.md, milestone-2.md, multi-repo-restructure.md

### Next_build.md — cleaned up
- Added restructure as completed item
- Stripped raw feedback notes (now only in Next_build_go_status.md)
- Updated M1b paths for repos/ prefix

## Decisions

- credit_scoring stays as gitlink (160000 mode) — preserves independent git history
- Root src/ and tests/ kept as pipeline staging areas (README shells remain)
- All task logs stay chronological at task-completed/ root (not per-repo)
- `docs/plans/` = active plans; `docs/archive/` = completed reference plans

## State after

```
superclean/
├── AGENTS.md
├── Next_build.md
├── opencode.jsonc
├── .opencode/
├── repos/
│   └── credit_scoring/
├── pipeline/
│   └── pull-and-clean.py
├── docs/
│   ├── plans/ (active)
│   ├── archive/ (completed)
│   └── *.md
├── task-completed/
└── src/ + tests/ (pipeline staging)
```

## Follow-ups

- [ ] M1b — clean up repos/credit_scoring/ root artifacts
- [ ] Pull next GitHub repo and run through lifecycle
- [ ] M2 — build core analysis pipeline

## Commits

```
19a1ba6 refactor: multi-repo foundation — repos/, pipeline/, docs/archive/
42dffb1 docs: update Next_build.md — add restructure as completed
```

## Time

~20 min
