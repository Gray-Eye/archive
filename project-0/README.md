# Project 0 — The Agentic Development Blueprint

**Project 0** is a meta-project: a bootstrappable, convention-driven starting point for any software project, designed specifically for AI-agentic development. It does not contain application code. Instead, it contains the _blueprint_ for creating application projects — a reusable skeleton that any AI agent (or human) can instantiate into a new, fully-structured repository.

The project has three conceptual layers:

- **`blueprint/`** — The "why": convention documents that explain project structure, workflow, and agentic patterns.
- **`templates/`** — The "what": Jinja2-style `.j2` files with `{{placeholders}}` that can be rendered into real files.
- **`scripts/`** — The "how": tooling (`render.py`, `init.sh`, `init.ps1`) that instantiates templates into a new project.

## Structure

```
project-0/
├── blueprint/          # The "why" — convention docs for agentic development
├── templates/          # The "what" — Jinja2 .j2 files with {{placeholders}}
├── scripts/            # The "how" — render.py + init.sh/init.ps1 tooling
├── examples/           # A worked example of an instantiated project
├── task-completed/     # The memory log — append-only task summaries
├── .opencode/          # OpenCode AI configuration
├── AGENTS.md           # Instructions for AI agents working inside this project
├── README.md           # This file
├── LICENSE             # Unlicense (public domain)
└── .gitignore
```

## Layers

### `templates/` — The Instantiation Engine

The `templates/` directory is the heart of Project 0. It contains Jinja2-style `.j2` files with `{{placeholders}}` that the template engine substitutes when creating a new project. Each file becomes a real file in the target project after rendering.

Includes templates for:

- **Git configuration** — `.gitignore` and `.gitattributes` with language-aware rules.
- **CI/CD** — GitHub Actions workflows (`.github/workflows/ci.yml`) with matrix strategies and a cross-platform `Makefile`.
- **Editor configuration** — `.editorconfig` for consistent editor settings across teams.
- **OpenCode AI configuration** — `.opencode/config.json` and `.opencode/instructions.md` tuned for the target project.
- **AGENTS.md** — Per-project agent instructions, pre-populated with the subagent offloading rule.
- **Bootstrap scripts** — `bootstrap.sh` and `bootstrap.ps1` for installing dependencies (npm, venv, cargo, etc.).
- **Project README stubs** — `src/README.md`, `tests/README.md`, `docs/README.md` with placeholder content.

The renderer (`scripts/render.py`) walks the template tree, substitutes `{{placeholders}}`, and writes the result to a target directory. It supports `--interactive` for prompting, `--dry-run` for preview, and optional Jinja2 engine (stdlib fallback if Jinja2 isn't installed).

### `examples/hello-world/` — A Concrete Reference

The `examples/hello-world/` directory was generated directly from the templates using the renderer. It shows exactly what `./scripts/init.sh my-project` produces. You can inspect it to see the rendered output of every template, or use it as a self-test to verify the template engine works correctly.

### `blueprint/` — The Convention Documents

The blueprint directory contains seven Markdown files that explain _why_ Project 0 is structured the way it is:

| File | Purpose |
|------|---------|
| `01-philosophy.md` | Agentic-first design principles |
| `02-structure.md` | Enforced folder layout and rationale |
| `03-conventions.md` | Git, naming, and documentation conventions |
| `04-workflow.md` | Agent-in-the-loop development lifecycle |
| `05-agentic-patterns.md` | Read-before-write, subagent fan-out, self-correction |
| `06-memory.md` | The append-only decision log system |
| `07-subagent-roles.md` | Standardized subagent types and contracts |

### `task-completed/` — The Memory Log

Every task writes a summary file to `task-completed/` before committing. This append-only log captures the state before the task, the goal, every file change with rationale, non-obvious decisions, and follow-ups. Future agents (and humans) can reconstruct the full project history without reading `git log`.

File naming convention: `YYYY-MM-DD_NNN-title.md`. See `blueprint/06-memory.md` for the full schema.

### `scripts/` — The Tooling

- **`render.py`** — Python template renderer. Walks `templates/`, substitutes `{{placeholders}}`, writes to target. Uses Jinja2 if available, falls back to stdlib regex. Supports `--interactive`, `--dry-run`, `--engine`, and `--var` for direct assignment.
- **`init.sh`** — Bash wrapper: runs `render.py` then `git init` in the new project.
- **`init.ps1`** — PowerShell equivalent of `init.sh`.

### `.opencode/` — AI Agent Configuration

Contains `config.json` and `instructions.md` that configure AI agent behavior when working on the blueprint itself. Skills like `render-templates` and `init-project` are defined here.

## Quick Start

```bash
# Instantiate a new project from this blueprint
./scripts/init.sh my-new-project
# or on Windows:
.\scripts\init.ps1 my-new-project
```

Use the `--interactive` flag to be prompted for project metadata:

```bash
./scripts/init.sh my-new-project --interactive
```

To understand the reasoning behind every decision, start with `blueprint/01-philosophy.md`.

> **For AI agents**: If you are an AI agent working inside this project, start by reading `AGENTS.md`, then read `blueprint/01-philosophy.md`. Always delegate implementation work to subagents.

## License

This is free and unencumbered software released into the public domain via the [Unlicense](https://unlicense.org/).
