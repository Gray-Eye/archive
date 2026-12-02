# Future: Auto-Log Plugin Hook

## Problem
Instructions-based auto-logging (AGENTS.md) works ~90% of the time, but relies on the AI remembering. A plugin hook is deterministic — it fires 100% of the time.

## Approach
Add a handler in the ECC plugin (`ecc-hooks.ts`) that auto-generates task summaries on session events.

## Trigger Options

### Option 1: `session.idle`
- Listen for `session.idle` after tool activity
- Check if files were edited (via `editedFiles` set) or todos were completed (via `todo.updated`)
- Check if a `task-completed/` file was created within the last 5 minutes
- If no summary exists but work was done, auto-generate a basic one

### Option 2: `todo.updated`
- Listen for all todos transitioning to `done: true`
- Prompt the AI to write a summary before idle

### Option 3: `tool.execute.after` batched
- After every N edits/writes, suggest writing a summary
- Less intrusive than session.idle

## Hook Registration
```typescript
// In ecc-hooks.ts return block:
"session.idle": async () => {
  if (editedFiles.size === 0) return

  const summaryDir = path.join(worktreePath, "task-completed")
  if (!fs.existsSync(summaryDir)) return

  const recent = fs.readdirSync(summaryDir)
    .filter(f => f.endsWith(".md"))
    .sort()
    .reverse()
    .slice(0, 1)

  // Check if latest entry is recent (< 5 min)
  if (recent.length > 0) {
    const stat = fs.statSync(path.join(summaryDir, recent[0]))
    const age = Date.now() - stat.mtimeMs
    if (age < 5 * 60 * 1000) return // Already logged
  }

  log("warn", "[ECC] Work detected but no task-completed summary found. Consider writing one.")
}
```

## Why Deferred
- Plugin requires TypeScript changes + `npm run build:opencode` to rebuild
- Instructions + `/log` command cover ~90% of cases
- Hook would be a safety net, not the primary mechanism
- Risk of false positives (work in progress, exploration)
