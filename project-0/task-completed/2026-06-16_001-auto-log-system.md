# Task: Implement auto-logging system for task summaries
# 1-line: Made task logging mandatory with Jinja2 template, stronger AGENTS.md language, and /log command

**Date:** 2026-06-16

## State before

Project 0 had a manual memory system in `task-completed/` with 3 entries (from 2026-06-15). The AGENTS.md said "delegate writing a memory entry to a Memory subagent" after each task — advisory language with no enforcement. No template existed for the summary format. No `/log` command existed. No plugin hook automation was considered.

## Goal

Make task summary writing automatic and mandatory instead of manual-and-optional. Specifically: (1) stronger mandatory language in AGENTS.md, (2) a Jinja2 template for consistency, (3) a `/log` command, (4) a documented future path for plugin hook automation.

## Changes

- **templates/task-completed.md.j2** — New Jinja2 template with 8 sections (Task, Date, State before, Goal, Changes, Decisions, State after, Follow-ups) serving as both human reference and machine-renderable template
- **AGENTS.md** — "Memory Logging" replaced by "Auto-Logging Protocol (MANDATORY)" with explicit language: "After EVERY task, BEFORE starting the next one, write a summary"
- **AGENTS.md** — "Current Session Context" updated to reference latest file by sort order instead of hardcoded filename
- **.opencode/instructions.md** — Added rule #5: "Log after every task. Non-negotiable."
- **blueprint/06-memory.md** — "Who Writes It" updated to mandatory language, template section added
- **~/.opencode/opencode.json** — New `/log` command added at user level (available in all projects)
- **docs/future/auto-log-hook.md** — Suggestion for plugin hook automation using session.idle/todo.updated events

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Language tone | MANDATORY + non-negotiable | Previous advisory language was too weak; AI needs clear directives |
| Template format | Jinja2 .j2 not plain .md | Consistent with Project 0's render.py pipeline; serves dual purpose (reference + renderable) |
| Command placement | User-level opencode.json | Makes `/log` available across all projects without per-project config |
| Hook automation | Deferred to docs/future/ | Plugin requires TypeScript rebuild; instructions catch ~90% of cases |

## State after

8 files changed/created across the project. The auto-logging system now has:
- A mandatory protocol in AGENTS.md (enforced by instruction)
- A reusable Jinja2 template
- A `/log` command for quick invocation
- A documented future path for plugin-level hooks
- This entry itself as proof that the system works

## Follow-ups

- Implement the plugin hook (see `docs/future/auto-log-hook.md`)
- Consider adding a pre-commit git hook that checks for missing task-completed entries
- Port the template and protocol to other projects (Blue Bet, etc.)
