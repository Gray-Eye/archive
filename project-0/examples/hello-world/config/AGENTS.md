# hello-world — AGENTS.md

## Core Rule: Subagent Offloading

When the main session receives a multi-step or complex request, **start subagents** (via the `task` tool) to handle individual work items. The main session should remain as clean as possible — it orchestrates, delegates, and reviews, but does not implement every detail.

## Project Context

- **Name:** hello-world
- **Author:** anon
- **Language:** generic
- **License:** Unlicense

## Conventions

- Follow the structure in `blueprint/02-structure.md`
- Use Conventional Commits
- Keep files under 400 lines
- Run `make lint && make test` before presenting results