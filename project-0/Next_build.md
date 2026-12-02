# Next Build — Project 0

Stay on the task until it's clearly validated. 
Use planner and/or orchestrator for multiple tasks.


## TASK 1 — Separate blueprint concerns from instantiation concerns

Many templates and configs mix what's for `project-0`'s own development with what should be passed to new projects (e.g., `opencode.jsonc` referencing `blueprint/`). The goal is to cleanly separate:

- **project-0 core** — files that support the blueprint itself (blueprint docs, render scripts, AGENTS.md with build instructions)
- **instantiation layer** — what gets rendered into a new project (no blueprint references, no render tooling)

Outcome: running `init.ps1 superclean` should produce a project that never mentions `blueprint/`.

## TASK 2 — Build cross-session memory from task-completed/ logs

The `task-completed/` directory accumulates structured summaries across every session. These can be mined to build a persistent memory base — a log or database the user can query across sessions to reconstruct context, decisions, and project evolution.

Goal: design a system that extracts, indexes, and surfaces `task-completed/` entries as persistent memory.