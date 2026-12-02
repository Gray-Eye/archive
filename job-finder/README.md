# Job-Finder

Autonomous job application pipeline — scrape, score, prepare, apply, monitor.

## Pipeline

1. **Find Offer** — Scrape job boards, extract listings
2. **Processing** — Clean text, extract skills/salary/location
3. **Classify & Score** — Categorize, rank against your profile
4. **Prepare Application** — Select CV, generate cover letter
5. **Apply / Report** — Submit or queue for human review
6. **Monitor & Viz** — Dashboard with pipeline metrics

## Status

Pre-implementation. See `MDA.md` for the 48 must-define areas that need decisions before coding begins.

## Quick Start

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

## Project

```
src/              # Pipeline modules (6 stages)
tests/            # Test suite mirrors src/
docs/             # Documentation
MDA.md            # Must-define areas (gap analysis)
AGENTS.md         # AI agent instructions
Next_build.md     # Current task queue
```

## Grey Eye Workspace

Part of the [Grey Eye](https://github.com/anomalyco/Grey-Eye) workspace.
