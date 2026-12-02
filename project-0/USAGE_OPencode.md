# OpenCode Usage Guide for Project 0

## 1. Overview

[OpenCode](https://opencode.ai) is an AI-powered coding assistant that runs in the terminal. Within **Project 0 — the Agentic Development Blueprint**, OpenCode provides the runtime for AI coding sessions: it orchestrates agents, executes commands, loads skills, and manages context. Every interaction with Project 0 flows through OpenCode's session model — the main session delegates to subagents, calls commands for structured workflows, and loads skills for domain-specific patterns.

## 2. Commands

OpenCode commands are registered in `opencode.json`. Each command maps to a template, optionally delegates to a subagent, and can be invoked via `/command-name`.

| Command | Description | Delegates To |
|---------|-------------|-------------|
| `/plan` | Create a detailed implementation plan for complex features | planner |
| `/tdd` | Enforce TDD workflow with 80%+ test coverage | tdd-guide |
| `/code-review` | Review code for quality, security, and maintainability | code-reviewer |
| `/security` | Run comprehensive security review | security-reviewer |
| `/build-fix` | Fix build and TypeScript errors with minimal changes | build-error-resolver |
| `/e2e` | Generate and run E2E tests with Playwright | e2e-runner |
| `/refactor-clean` | Remove dead code and consolidate duplicates | refactor-cleaner |
| `/orchestrate` | Orchestrate multiple agents for complex tasks | planner |
| `/update-docs` | Update documentation | doc-updater |
| `/update-codemaps` | Update codemaps | doc-updater |
| `/verify` | Run verification loop | — |
| `/eval` | Run evaluation against criteria | — |
| `/log` | Write a task-completed summary entry | — |
| `/checkpoint` | Save verification state and progress | — |
| `/learn` | Extract patterns and learnings from session | — |
| `/test-coverage` | Analyze test coverage | tdd-guide |
| `/instinct-status` | View learned instincts | — |
| `/evolve` | Cluster instincts into skills | — |
| `/projects` | List known projects and instinct stats | — |
| `/hookify` | Create hooks to prevent unwanted behaviors from conversation analysis or explicit instructions | — |

All command templates live in `~/.opencode/commands/`.

## 3. Subagents

OpenCode ships with a set of built-in agents. Project 0 maps its standardized subagent roles (defined in `blueprint/07-subagent-roles.md`) to these agents — and adds several domain-specific ones:

| OpenCode Agent | Project 0 Role | Purpose |
|---------------|---------------|---------|
| `planner` | Planning | Implementation planning |
| `architect` | Architecture | System design |
| `tdd-guide` | TDD enforcement | Test-driven development |
| `code-reviewer` | Review | Code review |
| `security-reviewer` | Security | Security analysis |
| `build-error-resolver` | Build fixes | Build error fixes |
| `e2e-runner` | E2E testing | E2E tests |
| `refactor-cleaner` | Refactoring | Dead code cleanup |
| `doc-updater` | Documentation | Documentation updates |
| `database-reviewer` | Database | SQL/schema optimization |
| `go-reviewer` | Go review | Go code review |
| `go-build-resolver` | Go build | Go build fixes |

Project 0's five core roles (Implementation, Survey, Memory, Review, Config) are filled by the OpenCode agents above depending on the task. The main session spawns subagents via the `task` tool; subagents return a brief summary, not raw output.

## 4. Auto-Logging Protocol

Mandatory per `AGENTS.md`. After EVERY task, BEFORE starting the next, write a summary to `task-completed/`.

- **File:** `task-completed/YYYY-MM-DD_NNN-title.md` (increment NNN per day)
- **Template:** `templates/task-completed.md.j2` (11 sections)
  - Task / Date / State before / Goal / Changes / Decisions / State after / Follow-ups / Commands / Skills / Time
- **Delegation:** Use `/log` command or a Memory subagent
- **Session start:** Always read the latest 1–3 summaries for context

> This is not optional. The summary captures decisions, state changes, and follow-ups so the next session can resume without replaying the full conversation.

## 5. Workflow Tips

### Context Window Management
Avoid exceeding 80% of the context window. If approaching the limit, use `/compact` at a logical boundary (after completing a milestone, before starting a new phase). Strategic compaction preserves focused context.

### Subagent Delegation
The main session orchestrates; subagents implement. Keep the main session lean by spawning Survey subagents to research, Implementation subagents to write code, and Review subagents to check output. Never let the main session read full subagent output — trust the summary.

### Template-First Thinking
If a file pattern might be reused across projects, add a `.j2` template to `templates/` first, then instantiate it. This grows the blueprint organically rather than hardcoding repeated patterns.

### Session Start Ritual
1. Read `Next_build.md` for the current task queue
2. Read the latest 1–3 entries from `task-completed/` for context
3. Consult relevant `blueprint/` docs before modifying project structure

## 6. Skills

Skills are loaded on demand for domain-specific workflows. Key installed skills:

| Skill | Purpose |
|-------|---------|
| `tdd-workflow` | Test-driven development with 80%+ coverage — write tests first (RED), implement (GREEN), refactor (IMPROVE) |
| `e2e-testing` | Playwright E2E patterns — Page Object Model, flaky test strategies, CI/CD integration, artifact management |
| `verification-loop` | Comprehensive quality gate — build verification, type check, lint, test suite, security scan, diff review |
| `error-handling` | Robust error handling patterns across TypeScript, Python, and Go — typed errors, retries, circuit breakers |
| `eval-harness` | Eval-driven development — define pass/fail criteria before implementation, track pass@k metrics |
| `strategic-compact` | Context management — suggests manual `/compact` at logical intervals to preserve reasoning quality |
| `continuous-learning-v2` | Instinct-based learning — observes sessions via hooks, creates atomic instincts with confidence scoring, evolves them into skills |
| `hookify-rules` | Hook rule creation — write and manage OpenCode hook rules to enforce desired behaviors |

Skills live in `~/.opencode/skills/` and are loaded via the `skill` tool or triggered automatically by matching keywords in the conversation.
