# Structure — Where Everything Goes and Why

## Enforced Layout

```
{{project_name}}/
├── src/                  # Source code (language-agnostic)
├── tests/                # Tests mirror src/ structure
├── docs/                 # Project documentation
├── scripts/              # Build, CI, dev tooling
├── .github/workflows/    # CI/CD pipeline definitions
├── .opencode/            # AI agent configuration
├── AGENTS.md             # Instructions for AI agents
├── README.md
├── LICENSE
└── .gitignore
```

## Why This Layout

| Directory | Purpose | Why |
|-----------|---------|-----|
| `src/` | All production source code | Agents need a single entry point to scan for entrypoints, imports, and APIs |
| `tests/` | Tests, 1:1 mirror of `src/` | An agent can find the test for `src/foo/bar.py` at `tests/foo/bar.py` without guessing |
| `docs/` | Documentation | Agents read docs before modifying code; keeps docs discoverable |
| `scripts/` | Automation | Separates one-shot tooling from production code; avoids `src/` bloat |
| `.github/workflows/` | CI pipeline | Declarative CI means agents can validate changes without manual commands |
| `.opencode/` | AI agent config | Holds the specific instructions, context, and rules for the AI working on this project |

## Rules

1. **No top-level loose files** beyond `README.md`, `LICENSE`, `.gitignore`, `AGENTS.md`, `opencode.jsonc`, and the project's primary config file (`package.json`, `Cargo.toml`, `pyproject.toml`, etc.).
2. **Source and tests mirror** each other. If `src/api/v1/users.ts` exists, `tests/api/v1/users.test.ts` must exist.
3. **Scripts go in `scripts/`**, never in `src/`. Add `scripts/` to PATH only in dev environments.
