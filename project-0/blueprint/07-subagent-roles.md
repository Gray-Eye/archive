# Subagent Roles — Standard Agent Types Used in This Project

## Purpose

Project 0 uses a standardized set of subagent roles so that any main session can reliably delegate work. The main session orchestrates; subagents execute. Each role has a clear boundary, a predictable input/output contract, and a specific trigger. This avoids ambiguity about which kind of subagent to spawn for a given work item.

## Role Definitions

| Role | Purpose | When to create | Typical inputs |
|------|---------|----------------|----------------|
| **Implementation Subagent** | Writes code, creates files, runs commands | When new code or files need to be created | Task spec, relevant files to read |
| **Survey Subagent** | Researches codebase, reads files, gathers context | Before making changes that require understanding existing code | Files to read, questions to answer |
| **Memory Subagent** | Writes task-completed/ memory entries | After a task is complete, before commit | List of changes, decision log |
| **Review Subagent** | Reviews output for consistency and correctness | After an implementation subagent has written files | The files produced, the spec |
| **Config Subagent** | Manages configuration files, templates, conventions | When changing project configuration or adding new conventions | The config files to modify |

## Creation Pattern

To create a subagent, use the `task` tool with the following guidelines:

1. **Give it a clear 3–5 word description** — e.g., "Implement user auth controller" or "Survey existing API routes"
2. **Include specific file paths and requirements** — tell it exactly which files to read, modify, or create
3. **Tell it whether to write files or only research** — Survey subagents should never write files; Implementation subagents should
4. **Tell it to return a summary** — the subagent returns a brief summary to the main session, not the full raw output

## Communication Pattern

- **Subagents return a brief summary** to the main session after completing their work
- **The main session does not read the full output** — it trusts the subagent's summary and reviews the files directly if needed
- This keeps the main context window lean and avoids information overload

## Interaction Diagram

```
Main Session
├── Subagent: Survey (reads files, returns summary)
├── Subagent: Implement (writes code/files, returns summary)
├── Subagent: Review (checks consistency, returns findings)
└── Subagent: Memory (logs to task-completed/, returns confirmation)
```
