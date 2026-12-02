# Memory System — The Append-Only Project Log

## Purpose

The `task-completed/` folder is an append-only memory log. Every task writes one markdown file summarizing what happened, why, and what was decided. This lets future agents (and humans) reconstruct the full project history without reading git log.

## File Naming

`task-completed/YYYY-MM-DD_NNN-title.md` where:

- `YYYY-MM-DD` is the date the task completed
- `NNN` is a zero-padded sequence number (001, 002...), reset per day
- `title` is a brief kebab-case slug (e.g., `initial-scaffold`, `setup-ci-pipeline`)

## Required Sections

Each memory entry must contain these sections:

| Section | Content |
|---------|---------|
| **Task** | One-line title |
| **Date** | ISO date |
| **State before** | What existed before this task |
| **Goal** | Why we did this task — the user's request verbatim or summarized |
| **Changes** | List of files created/modified, with *why* each exists |
| **Decisions** | Non-obvious choices made (e.g., license choice, tooling decisions, trade-offs) |
| **State after** | What the project looks like now |
| **Follow-ups** | Things deliberately deferred that might be wanted later |
| **Commands** | Subagents and `/` commands invoked during the task (e.g., `planner`, `/tdd`) |
| **Skills** | ECC skills leveraged (e.g., `tdd-workflow`, `verification-loop`) |
| **Time** | Duration and/or timestamp (e.g., `2026-06-16 14:30–15:45`, `~75m`) |

## Who Writes It (MANDATORY)

- At the end of EVERY task, a summary MUST be written — this is non-negotiable
- Use a Memory subagent or the `/log` command to write it
- The main session writes the file directly only if no subagent is available
- The memory file is committed alongside the task's code changes

## Template

A Jinja2 template lives at `templates/task-completed.md.j2` serving as:
- **Reference**: Human-readable format guide
- **Renderable**: Machine-processable via `scripts/render.py` for new projects

## How Agents Use It

- Before starting any task, read the latest 1–3 memory files for context
- When making a decision, search existing memory files to see if the same decision was already made
- When onboarding onto a project, read all memory files from newest to oldest

## Retention

- Keep everything — files are small markdown
- If the folder exceeds 100 files, add an `INDEX.md` with one-line-per-file summary
- Never edit or delete existing memory files (append-only)
