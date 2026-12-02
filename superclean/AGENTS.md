# superclean — AGENTS.md

## Identity

**superclean** is Grey Eye's multi-repo cleaning factory.
It pulls repos, rewrites code for efficiency, enforces tests, documents
everything, and evolves into an omni autonomous analyst.

## Core Rule: Subagent Offloading

When the main session receives a multi-step or complex request, **start subagents**
(via the `task` tool) to handle individual work items. The main session orchestrates,
delegates, and reviews — it does not implement every detail.

## Purpose: Multi-Repo Cleaning Factory

Every repo that passes through superclean follows the same lifecycle:

```
Pull → Scan → Clean → Test → Document → Report
```

The full clean-up — better code, real tests, clear docs, measurable report.
After enough repos, the pipeline evolves into an omni autonomous analyst.

| Step | What happens | Output lands in |
|------|-------------|-----------------|
| Pull | Clone repo into `repos/<name>/`, snapshot originals to `v1/` | `repos/<name>/` |
| Scan | Inventory files, detect hardcoded paths, duplicates, binary artifacts | `repos/<name>/docs/scan-report.md` |
| Clean | Restructure code, remove hardcoded paths, add types + docstrings | `repos/<name>/src/` |
| Test | Build test suite (min 3 files), verify runnable | `repos/<name>/tests/` |
| Document | Write repo-specific docs, update global inventory | `repos/<name>/docs/`, `docs/complete_repo_inventory.md` |
| Report | Generate before/after cleaning report with metrics | `repos/<name>/pipeline/cleaning_report.md` |

## Local Agents

| Agent | File | Purpose |
|-------|------|---------|
| pimp-my-task | `.opencode/agents/pimp-my-task.md` | Sharpens task descriptions for execution quality |

## Conventions

- **Conventional Commits** — `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`
- **Keep files under 400 lines**
- **One primary export per file**
- **Log every task** — write a summary to `task-completed/` before moving on
- **Log context switches** — write a summary to `compaction-report/` before /compact commands, using `YYYY-MM-DD_NNN-compact-title.md` with a separate counter
- **Verify before presenting** — run lint/tests/typecheck

## Session Protocol

### Before Starting
- Read `Next_build.md` for current task queue.
- If resuming, read the latest 1-3 entries from `task-completed/`.
- Confirm with the user before executing.

### During Work
- Work **one task at a time**. Do not proceed until validated.
- Use subagents for multi-step work. Keep the main session clean.
- Before a major context switch, write a backup of important milestones.

### After Each Task
1. Write a summary to `task-completed/YYYY-MM-DD_NNN-title.md`.
2. Each summary starts with `# 1-line:` for quick scanning.
3. Update `Next_build.md` to reflect completion.

## Project Structure

```
superclean/
├── AGENTS.md              # This file — identity, protocol, structure
├── Next_build.md          # Task queue (superclean-level work)
├── opencode.jsonc         # OpenCode project config
├── .opencode/
│   ├── agents/            # Custom subagent definitions
│   ├── config.json
│   └── instructions.md
├── repos/                 # All pulled & cleaned repos
│   ├── credit_scoring/    # [Template] Cleaned repo with src/ tests/ docs/ pipeline/
│   │   ├── src/
│   │   ├── tests/
│   │   ├── docs/
│   │   ├── v1/            # Original archive (read-only reference)
│   │   └── pipeline/      # Upgrade tools (cleaning_report.py etc.)
│   └── <next_repo>/       # Next repo follows same layout
├── pipeline/              # Shared cleaning engine
│   ├── pull-repo.py       #   Clone + setup + initial scan
│   ├── clean.py           #   Code cleaner
│   └── templates/         #   File templates for new repos
├── docs/                  # superclean-level shared docs
│   ├── plans/             # Active implementation plans
│   ├── archive/           # Completed / one-time plans
│   ├── complete_repo_inventory.md
│   ├── free-hosting-options.md
│   └── defining-custom-subagents.md
├── task-completed/        # Session logs (chronological, all repos)
├── compaction-report/     # Context switch / /compact logs (separate counter)
└── tests/                 # Pipeline tests only
```

## Directory Roles

| Directory | Contains | Agent navigation hint |
|-----------|----------|----------------------|
| `repos/` | One subdirectory per pulled repo. Each repo is self-contained (src, tests, docs, v1, pipeline). | Working here means you're cleaning a specific repo. |
| `pipeline/` | Shared scripts for the pull→clean→test→document→report lifecycle. | Working here means you're improving the engine. |
| `docs/` | superclean-wide documentation. Per-repo docs live inside `repos/<name>/docs/`. | Read here for inventory, plans, hosting research. |
| `docs/plans/` | Active implementation plans (future work, approved). | Read here before starting a new milestone. |
| `docs/archive/` | Completed / one-time implementation plans (historical reference). | Don't modify — reference only. |
| `task-completed/` | Chronological session logs. Filename: `YYYY-MM-DD_NNN-title.md`. | Read latest 1-3 entries when resuming. |
| `compaction-report/` | Context switch / /compact logs. Filename: `YYYY-MM-DD_NNN-compact-title.md`. Separate counter. | Read when resuming after a context switch. |

## How to Audit Actions

| You want... | Look at... |
|-------------|-----------|
| What happened this session? | `task-completed/` entries sorted by date |
| What context switches happened? | `compaction-report/` entries sorted by date |
| What files changed? | Git log + `task-completed/` changes section |
| What decisions were made? | "Decisions" section in each `task-completed/` entry |
| Current state? | `Next_build.md` + latest `task-completed/` entry |
