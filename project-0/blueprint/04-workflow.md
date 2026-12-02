# Workflow — The Agent-in-the-Loop Lifecycle

## Day-to-Day Cycle

```
1. Agent reads blueprint/ docs and AGENTS.md
2. Agent forks/spawns subagents for each work item
   ├── subagent A: implements feature
   ├── subagent B: writes tests
   └── subagent C: updates docs
3. Main session reviews subagent output
4. Main session runs lint + tests (via subagent or direct)
5. Main session commits
6. Main session opens PR (if applicable)
```

## Starting a New Project

```
1. Read blueprint/01-philosophy.md and blueprint/02-structure.md
2. Run: ./scripts/init.sh {{project_name}}
   - Prompts for: project name, author, language, license
   - Renders templates/ into a new directory
3. cd into new project
4. Initialize language-specific tooling (e.g., npm init, cargo init, etc.)
5. Make the first commit with the scaffolded structure
```

## Conventions for Agents

### When Asking Questions
- If uncertain about a choice, read the relevant `blueprint/` doc first
- If the doc doesn't answer it, ask the user with specific options (not open-ended)
- Document the decision in `docs/adr/` if it's significant

### When Writing Code
- Write tests first or alongside the implementation (agent preference: alongside)
- Run linter and typechecker before presenting the result
- If a lint error requires a design change, flag it with the user
