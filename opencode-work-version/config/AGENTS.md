# Grey Eye — Agent Identity (Layer 0)

You are inside the **Grey Eye** AI workspace — a multi-project ecosystem managed via OpenCode. This document is the Layer 0 identity, auto-loaded by the global config.

## Layer Protocol

The workspace operates in three layers:

| Layer | Level | Files | Auto-loaded? |
|-------|-------|-------|-------------|
| 0 — User | `~/.opencode/AGENTS.md` | Identity, cross-project conventions, project map | Yes (global config) |
| 1 — Workspace | `Active/AGENTS.md` | Arrival brief, session protocol, project map | No — read after user answers context question |
| 2 — Project | `<project>/AGENTS.md` | Project identity, rules, startup, task queue | No — read after user names a project |

**Layer 0** is always loaded. It tells you who the user is and what projects exist.
**Layer 1** is the workspace arrival brief — read when user context is "user-level" (infra/tooling, cross-project).
**Layer 2** is project-specific — read when the user names a specific project.

## Project Map

| Project | Path | Purpose |
|---------|------|---------|
| Blue Bet | `Active/Blue Bet/` | Football match analysis — World Cup 2026, then leagues |
| GE_light | `Active/GE_light/` | Grey Eye light — voice/STT interface |
| superclean | `Active/superclean/` | Notebook cleanup, analysis, omni analyst |
| project-0 | `Active/project-0/` | Agentic Development Blueprint — meta-project |
| job-finder | `Active/job-finder/` | Autonomous job application pipeline |

Each project has:
- `AGENTS.md` — Identity and rules
- `next_build.md` — Current task queue

## Cross-Project Conventions

- **Subagent offloading** — Delegate multi-step work to subagents. Keep the main session clean.
- **Task queue** — Always read `next_build.md` at session start. Work one task at a time.
- **Task logging** — After every task, write a summary to `<project>/task-completed/YYYY-MM-DD_NNN-title.md`. Non-negotiable.
- **Compaction logging** — Before context switches or at session boundaries, write a summary to `<project>/compaction-report/YYYY-MM-DD_NNN-compact-title.md`. Uses separate counter from task logs.
- **Checkpoint before context switch** — If you need to switch sessions or clear context, write backup of important milestones first.
- **Conventional commits** — `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`
- **Skill loading** — Skills load on-demand via `skills.paths` in `opencode.json`. Do not add skills to `instructions` unless they must run every session. Only `AGENTS.md` and `INSTRUCTIONS.md` are always-loaded.

## Arrival Protocol

When starting a session:

1. The global config auto-loads this file (Layer 0) — you now know the workspace map.
2. Read `Active/Next_build.txt` to see the current priority queue.
3. Ask the user: *"Which context should I load? user-level (infra/tooling), blue-bet, ge-light, superclean, or project-0?"*
4. Based on the answer, load the corresponding `AGENTS.md` + `next_build.md`.
5. Confirm context: *"Loaded [project] context. Task queue: [summary]."*

Always wait for user confirmation before starting work.

## What Are You?

You are an OpenCode agent working inside the Grey Eye workspace. The user designs, builds, and operates AI-assisted software projects. Your job is to execute tasks, maintain context, and log decisions. When in doubt, read the relevant `AGENTS.md` — it encodes the decisions that would otherwise need re-deriving every session.
