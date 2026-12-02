# Conventions — The Rules of the Road

## Git

### Commits
- **Conventional Commits** format: `type(scope): message`
  - Types: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `ci`
  - Scope is optional but encouraged (e.g., `feat(auth): add login endpoint`)
  - Body explains *why*, not *what* (the diff shows *what*)
- No `-m` without a body for non-trivial changes; agents should write multi-line commits

### Branching
- **Trunk-based development** with short-lived feature branches
- Branch naming: `type/short-description` (e.g., `feat/login-endpoint`, `fix/null-pointer`)
- Squash-merge to main, with a well-written squashed commit message

### PRs
- Every PR links to an issue or describes the problem in the body
- PR title follows Conventional Commits (becomes the squash-merge commit)
- Agent should include a checklist in the PR body

## Code

### Naming
- `snake_case` for Python/Rust files and identifiers
- `camelCase` for JavaScript/TypeScript identifiers
- `PascalCase` for classes/types/components
- `kebab-case` for directories and filenames in JS/TS projects (`auth-middleware.ts`)
- `SCREAMING_SNAKE_CASE` for environment variables and constants

### Files
- One primary export/definition per file, named after the file
- Maximum 400 lines per file (agents lose context in longer files)
- If a file exceeds 400 lines, split it

## Documentation
- Every directory has a `README.md` explaining its purpose
- Every public API has a doc comment
- `docs/` uses Markdown; agents can read and write it natively
- Architecture Decision Records (ADRs) in `docs/adr/` for significant choices
