# How to Define a Custom Subagent in OpenCode

A practical guide based on building the `pimp-my-task` agent in superclean.

## Two ways to define an agent

### 1. Inline (in `opencode.jsonc`)

Best for simple agents that don't need much prompt space.

```json
{
  "agent": {
    "my-agent": {
      "description": "One sentence: what it does AND when to use it.",
      "mode": "subagent",
      "model": "anthropic/claude-sonnet-4-6",
      "permission": { "edit": "ask", "bash": "deny" },
      "prompt": "You are a specialized agent that..."
    }
  }
}
```

### 2. File-based (recommended)

Best for non-trivial agents with detailed instructions.

```
.opencode/agents/<name>.md        # directory form
.opencode/agent/<name>.md         # alternative directory form
```

**Frontmatter fields** (YAML between `---`):

| Field | Required | Description |
|-------|----------|-------------|
| `description` | Yes | What it does AND when to trigger. Front-load trigger keywords. |
| `mode` | Yes | `subagent`, `primary`, or `all` |
| `model` | No | Provider/model override. Defaults to session model. |
| `permission` | No | Per-tool overrides: `{ edit: "deny", bash: "ask" }` |
| `disable` | No | `true` to disable a built-in agent |
| `hidden` | No | `true` to hide from TUI autocomplete |

**The body becomes the agent's prompt.** Don't put a `prompt:` field in frontmatter.

Example from superclean:

```markdown
---
description: Enhances task descriptions in Next_build.md for execution quality.
mode: subagent
---

You are **pimp-my-task**, an agent specialized in sharpening task descriptions...

## Workflow
1. Read the file.
2. Rewrite for clarity and actionability.
3. Present before/after diff.
4. Ask the user to verify before writing.
```

## Registration

After creating the file, register it in `opencode.jsonc` so the system discovers it:

```json
{
  "agent": {
    "pimp-my-task": {
      "description": "Enhances task descriptions in Next_build.md for execution quality.",
      "mode": "subagent"
    }
  }
}
```

If you skip registration, the agent will still be auto-discovered from
`.opencode/agents/<name>.md`, but explicit registration is safer.

## Lifecycle

1. **Define** the agent file.
2. **Update** `opencode.jsonc` with the agent entry.
3. **Restart** OpenCode (config is loaded at startup only).
4. **Invoke** by using `@agent-name` in your prompt, or via the `task` tool
   with the appropriate `subagent_type`.

## Tips

- Keep `description` concrete and front-loaded with trigger keywords so the
  model knows when to use it.
- Set `permission: { edit: "deny" }` for read-only review agents.
- Use `disable: true` to turn off a built-in agent you don't want.
- File-based agents support full markdown formatting in the prompt body.

## Reference

Full schema: <https://opencode.ai/config.json>
Local skill: `customize-opencode` (available in OpenCode's skill list)
