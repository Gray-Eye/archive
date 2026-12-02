# Philosophy — Why This Blueprint Exists

## Agentic-First Design

Traditional project templates assume a human will read, edit, and maintain every file. Project 0 is designed for a world where **AI agents are the primary operators** — they create files, run commands, check lints, and iterate. Every decision in this blueprint serves that reality.

## Principles

### 1. Explicit Over Implicit
Agents don't infer convention from social context. Every rule, structure, and expectation must be documented in a file an agent can read. Hence `blueprint/`, `AGENTS.md`, and typed-out conventions.

### 2. Subagent Offloading
A single AI session has limited context. Complex projects should be built by **orchestrating subagents** — each handles one unit of work (e.g., "set up CI", "write the CLI parser") while the main session stays lean and coordinates.

### 3. Idempotent Tooling
Scripts should be safe to run multiple times. Templates should produce deterministic output from the same inputs. An agent should be able to re-run a bootstrap without fear of corruption.

### 4. Cross-Platform by Default
Agents run on any machine. Scripts come in both Bash and PowerShell variants. Paths use forward slashes where possible. CI templates target both Linux and Windows runners.

### 5. Self-Documenting
Every directory has a README explaining its purpose. Every template has comments explaining what each placeholder does. The blueprint is both the instruction manual and the implementation.

## What This Is Not

- Not a framework or library
- Not tied to any language or runtime
- Not a starter kit you clone and delete the parts you don't need

It is a **specification** — one that an AI agent can read, understand, and execute.
