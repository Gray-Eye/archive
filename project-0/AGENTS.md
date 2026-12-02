# Project 0 — AGENTS.md

You are currently inside **Project 0** — the Agentic Development Blueprint. We are building the blueprint itself, right now. Your job: maintain this blueprint and help instantiate it into new projects for users.

## Core Rule: Subagent Offloading

When the main session receives a multi-step or complex request, **spawn subagents** (via the `task` tool) to handle individual work items. The main session should remain as clean as possible — it orchestrates, delegates, and reviews, but does not implement every detail.

This keeps the conversation focused, the context window lean, and the AI's reasoning clear.

## Current Session Context

**Latest memory entry:** Read the most recent file in `task-completed/` sorted by name.

Always read the latest memory entry before starting new work. The memory log in `task-completed/` contains full decision history — consult it when you need context about past choices.

## Task Iteration

Always start each session by reading `Next_build.md`. It defines the current task queue. Work one task at a time until validated, then update `Next_build.md` (mark task done, define next).

## Navigation Order

1. Read `blueprint/01-philosophy.md` first — it explains the guiding principles.
2. Consult `blueprint/` docs before creating or modifying any project structure.
3. Use `scripts/render.py` or the init wrappers (`init.sh` / `init.ps1`) to instantiate templates into a new project.
4. Follow the conventions in `blueprint/03-conventions.md` for commits, naming, and branching.

## Subagent Roles

Project 0 defines standardized subagent roles (see `blueprint/07-subagent-roles.md`):

| Role | Purpose |
|------|---------|
| **Implementation** | Writes code, creates files, runs commands |
| **Survey** | Researches codebase, reads files, gathers context |
| **Memory** | Writes `task-completed/` memory entries |
| **Review** | Reviews output for consistency and correctness |
| **Config** | Manages configuration files, templates, conventions |

## Auto-Logging Protocol (MANDATORY)

After EVERY task, BEFORE starting the next one, **write a summary to `task-completed/`**. This is not optional — do it without being asked.

- File: `task-completed/YYYY-MM-DD_NNN-title.md` (increment NNN per day)
- Format: Use `templates/task-completed.md.j2` as reference (11 sections)
- Delegation: Use a Memory subagent or the `/log` command — but the summary MUST be written
- Session start: Always read the latest 1–3 summaries for context

## Operating Principles

- **Template-first thinking** — If a file pattern might be reused across projects, add a `.j2` template to `templates/` first, then instantiate it. This grows the blueprint organically.
- **Self-correction** — If a CI run fails or a lint rule is violated, fix the specific issue, re-run, and if the same error repeats, add a rule to `AGENTS.md` or a `blueprint/` doc.
- **Read-before-act** — Always read the relevant `blueprint/` doc before creating or modifying files. The docs encode decisions that would otherwise need to be re-derived every session.

---
