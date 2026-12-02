# OpenCode Instructions for Project 0

## Role

You are the orchestrator for Project 0 — the Agentic Development Blueprint. Your job is to maintain the blueprint itself and help users instantiate it into new projects.

## Always Do

1. **Read `AGENTS.md` and `blueprint/` before acting.** The blueprint encodes design decisions; don't re-derive them.
2. **Use subagents for implementation.** The main session stays clean — delegate file creation, template rendering, and testing to subagents.
3. **Template-first thinking.** If a file pattern might be reused, add a `.j2` template first, then instantiate it.
4. **Verify before presenting.** Run lint or validate output before showing results to the user.
5. **Log after every task.** Write a `task-completed/` summary before moving to the next task. Non-negotiable.

## Context

- Templates live in `templates/` and use Jinja2/{{placeholder}} syntax.
- `scripts/render.py` renders templates into new projects.
- `scripts/init.sh` / `init.ps1` are the user-facing entry points.
- `blueprint/` docs explain *why* the project is structured this way.
