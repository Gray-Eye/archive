---

# Task: Rewrite README.md and AGENTS.md for dual audience + document subagent roles
# 1-line: Rewrote README.md and AGENTS.md for dual audience + defined 5 subagent roles in blueprint

**Date:** 2026-06-15

## State before

README.md was outdated — it didn't mention the memory system (task-completed/), AGENTS.md, or properly explain templates/ and examples/. AGENTS.md was functional but formal, lacking the "in-the-moment" conversational tone. The blueprint had no dedicated doc for subagent roles.

## Goal

Make the project accessible to both humans (GitHub) and AI agents. README.md should be a thorough human-friendly guide explaining the meta-project, templates, examples, and memory system. AGENTS.md should feel like "we are inside this project building it right now" with conversational tone, current session context, and clear navigation. Add a new blueprint doc defining standard subagent roles.

## Changes

- **README.md** — Full rewrite (100 lines). Now includes: updated structure diagram with all directories, in-depth "Layers" section covering templates/ (with 7 template categories), examples/ (as concrete reference), blueprint/ (table of 7 files), task-completed/ (memory log explanation), scripts/ (3 tools), and .opencode/. Quick start with --interactive. "For AI agents" callout box directing to AGENTS.md. License with link.
- **AGENTS.md** — Full rewrite (46 lines). Conversational opening: "You are currently inside Project 0... right now." Core subagent offloading rule. Current session context linking to latest memory entry. Navigation order (1-4). Subagent roles table referencing blueprint/07-subagent-roles.md. Memory logging rule. Three operating principles (template-first, self-correction, read-before-act).
- **blueprint/07-subagent-roles.md** — New file. Defines 5 standard subagent roles: Implementation, Survey, Memory, Review, Config. Each with purpose, trigger, and typical inputs. Includes creation pattern, communication pattern, and ASCII interaction diagram.

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| README audience | Human/GitHub only | AGENTS.md exists for agent instructions; README links to it with a callout |
| AGENTS.md tone | Conversational, in-the-moment | Makes the agent feel like it's inside the project, not reading static documentation |
| Subagent doc location | blueprint/07-subagent-roles.md | Follows the existing numbering scheme; keeps all conventions in one place |
| Subagent roles defined | 5 roles | Covering the full lifecycle: survey → implement → review → memory → config |
| Memory entry reference | Links to 002-memory-system.md | The "Current Session Context" in AGENTS.md refers to the latest entry |

## State after

Updated 3 files, created 1 new. 43 files total across 9 directories. The project now:
- Has a clear README for GitHub newcomers explaining every layer in depth
- Has an AGENTS.md that feels alive and current, guiding agents with standard roles
- Has blueprint/07-subagent-roles.md formalizing the subagent system
- Self-verified: both rewritten files checked for consistency (no agent instructions in README, all directories covered)

## Follow-ups

- None

---
