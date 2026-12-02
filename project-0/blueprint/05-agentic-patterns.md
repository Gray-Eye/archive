# Agentic Patterns — How AI Agents Should Work With This Blueprint

## Pattern 1: Read-Before-Write

Before creating or modifying any file, the agent must read the relevant `blueprint/` doc. The docs encode decisions that would otherwise need to be re-derived every session.

## Pattern 2: Subagent Fan-Out

For any task with 3+ distinct steps:

```
Main Session
├── Subagent: Project Setup (dirs, git init, config files)
├── Subagent: Core Implementation (src/ code)
├── Subagent: Tests (tests/ mirroring src/)
├── Subagent: Documentation (docs/, README updates)
└── Subagent: CI (workflows, scripts)
```

The main session does **not** implement. It delegates, reviews, and signs off.

## Pattern 3: Template-First Thinking

When adding a new kind of file that might be reused across projects, **add a template first**, then instantiate it. This grows the blueprint organically.

## Pattern 4: Self-Correction

If a CI run fails or a lint rule is violated:
1. Read the error message
2. Fix the specific issue
3. Re-run the failing check
4. If the same class of error repeats, add a rule to `AGENTS.md` or a `blueprint/` doc
