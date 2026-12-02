# Task: Initial scaffold of Project 0 blueprint
# 1-line: Created blueprint structure with philosophy, conventions, 7 template categories, and Jinja2 renderer

**Date:** 2026-06-15

## State before

Empty directory at `C:\Users\gui\project-0\`. `git init` had been run but no files existed. No commits.

## Goal

Create a meta-project (Project 0) that serves as a bootstrappable blueprint for agentic software development. It should contain infrastructure, templates, and documentation describing how to create useful projects, rather than being a functional project itself.

## Changes

### Root files
- **README.md** — Project overview explaining the three layers (blueprint/, templates/, scripts/)
- **.gitignore** — Ignores Python cache, build outputs, OS files, IDE configs
- **LICENSE** — Unlicense (public domain dedication)
- **AGENTS.md** — Core rule: subagent offloading; instructions on how to use the blueprint

### blueprint/ (descriptive docs — the "why")
- **01-philosophy.md** — Agentic-first design principles (explicit over implicit, subagent offloading, cross-platform, self-documenting)
- **02-structure.md** — Enforced folder layout specification (src/, tests/, docs/, scripts/ with rationale)
- **03-conventions.md** — Git commit format (Conventional Commits), branching (trunk-based), naming, file limits
- **04-workflow.md** — Agent-in-the-loop lifecycle: read docs, fan-out subagents, review, verify, commit
- **05-agentic-patterns.md** — Read-before-write, subagent fan-out, template-first thinking, self-correction
- **06-memory.md** — Convention for the task-completed/ memory folder

### templates/ (instantiable .j2 files)
- **git/.gitignore.j2** — Language-aware .gitignore (python/node/rust branches via Jinja2)
- **git/.gitattributes.j2** — Cross-platform line-ending normalization
- **ci/.github/workflows/ci.yml.j2** — GitHub Actions CI with matrix strategies
- **ci/Makefile.j2** — Cross-platform Makefile (setup, lint, test, clean)
- **config/opencode.json.j2** — OpenCode AI configuration
- **config/AGENTS.md.j2** — Per-project agent instructions with subagent rule
- **config/.editorconfig.j2** — Consistent editor settings
- **scripts/bootstrap.sh.j2** — Bash dependency installer (npm/venv/cargo)
- **scripts/bootstrap.ps1.j2** — PowerShell equivalent
- **project/src/README.md.j2** — Source directory README stub
- **project/tests/README.md.j2** — Tests directory README stub
- **project/docs/README.md.j2** — Docs directory README stub

### scripts/ (runnable tooling)
- **render.py** — Stdlib-based template renderer with optional Jinja2 support. Walks template dir, substitutes {{placeholders}}, writes to target. Supports --interactive, --dry-run, --engine selection
- **init.sh** — Bash wrapper: runs render.py then git inits the new project
- **init.ps1** — PowerShell equivalent

### examples/hello-world/
- Instantiated from templates using: `--var project_name=hello-world --var author=anon --var language=generic --var license=Unlicense`
- Demonstrates what a rendered project looks like

### .opencode/ (AI config for the blueprint itself)
- **config.json** — Agents should delegate to subagents aggressively; render-templates and init-project skills defined
- **instructions.md** — Role, always-do list, context about templates/renderer/blueprint

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| License | Unlicense | Fully free, public domain, no restrictions on derived works |
| Template engine | Jinja2 syntax with stdlib fallback | Most educational; render.py auto-detects Jinja2 and falls back to regex substitution |
| Language | Language-agnostic | The blueprint must work for any tech stack; language-specific logic is handled by Jinja2 conditionals in templates |
| Scripting | Bash + PowerShell | Cross-platform support; each target OS gets a native entry point |
| File format | Hybrid (descriptive .md + instantiable .j2) | Docs explain *why*, templates provide *what* — agents need both |
| Config location | .opencode/ | Follows OpenCode conventions for AI agent configuration |
| Subagent rule | AGENTS.md | First-class rule embedded in the project's agent instructions |

## State after

38 files across 8 directories. A working blueprint with:
- 6 convention documents describing the project philosophy and rules
- 12 templates that can be rendered into a new project
- 3 scripts (Python + Bash + PowerShell) for instantiation
- A rendered hello-world example proving the system works
- OpenCode AI configuration for future sessions

Verified: render.py runs successfully and produces correct output from all templates.

## Follow-ups

- Add more language-specific templates (Go, C#, Java)
- Add pre-commit hook templates
- Add Docker/docker-compose templates
- Write a test suite for render.py
- Create an INDEX.md in task-completed/ when it exceeds 100 files
