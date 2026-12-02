# Job-Finder — AGENTS.md

## Identity

**Job-Finder** is an autonomous job application pipeline. It scrapes job boards, processes and scores offers against a user profile, prepares tailored applications (CV selection + cover letter generation), and optionally submits them. A monitoring dashboard tracks the full funnel from discovery to interview.

## Architecture

```
[Find Offer] → [Processing] → [Classify & Score] → [Prepare Application] → [Apply / Report]
    ↑                                                                              │
    └─────────────────────── [ Monitor & Viz ] ←───────────────────────────────────┘
```

| Stage | Module | Purpose |
|-------|--------|---------|
| 1 | `src/find_offer.py` | Scrape job boards, extract raw HTML, navigate pages |
| 2 | `src/processing.py` | Clean text, parse entities (skills, salary, location), extract features |
| 3 | `src/classify_score.py` | Categorize offers, score against user profile |
| 4 | `src/prepare_application.py` | Select best CV variant, generate cover letter |
| 5 | `src/apply.py` | Submit application or produce human-in-the-loop report |
| 6 | `src/monitor_viz.py` | Pipeline metrics, visualization dashboard |

## Must Define Areas

This project has two MDA documents:
- `docs/MDA.md` (v1) — 41 original gaps in Option | For | Against format. Stable baseline.
- `docs/MDA-v2.md` (v2) — 21 consolidated gaps with decision trees, 4 implementation profiles, and platform risk notes. Produced by the mda-analyst-v2 dual-agent adversarial loop.

Before implementing any stage, check both MDA documents for the relevant gaps.

Two MDA analyst agents are available:
- `mda-analyst` (`.opencode/agents/mda-analyst.md`) — v1 agent, standard gap analysis with Option | For | Against format.
- `mda-analyst-v2` (`.opencode/agents/mda-analyst-v2.md`) — v2 agent, dual-agent adversarial loop with 45-domain matrix, 4 implementation profiles, decision trees, and Why/Because paths.

## Core Rule: Subagent Offloading

When the main session receives a multi-step or complex request, **spawn subagents** (via the `task` tool) for individual work items. The main session orchestrates, delegates, and reviews — it does not implement every detail.

## Startup

```bash
# Create virtual environment
python -m venv .venv
source .venv/Scripts/activate   # Git Bash
.venv\Scripts\activate          # CMD

# Install dependencies
pip install -r requirements.txt

# Run pipeline (once implemented)
python src/find_offer.py
```

## Conventions

- **Conventional Commits** — `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`
- **Keep files under 400 lines**
- **One primary export per file**, named after the file
- **snake_case** for Python files and identifiers
- **SCREAMING_SNAKE_CASE** for env vars and constants
- **No mutation** — create new objects, never modify in place

## Session Protocol

### Before Starting
- Read `Next_build.md` for current task queue
- Read `MDA.md` for open decisions relevant to current work
- If resuming, read latest 1-3 entries from `task-completed/`
- Confirm with the user before executing

### During Work
- Work **one task at a time** until validated
- Use subagents for multi-step work
- Before major context switch, write backup of milestones

### After Each Task
1. Write summary to `task-completed/YYYY-MM-DD_NNN-title.md`
2. Each summary starts with `# 1-line:` for quick scanning
3. Update `Next_build.md` to reflect completion

## Dependencies

See `requirements.txt`. Initial stack (TBD via MDA):
- Playwright or requests + BeautifulSoup (scraping)
- SQLite (default data layer)
- Sentence-Transformers or Ollama (embeddings)
- Streamlit (dashboard)
- Loguru or stdlib logging

## Security

- Secrets go in `.env` only — never in code
- All processing local by default
- External API calls only with explicit user configuration
- No credentials committed to git
