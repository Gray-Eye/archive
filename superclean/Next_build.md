# Next Build — superclean

Focus on maintenance, reproducibility, and automation.

✅ **Restructure (multi-repo foundation) complete** — see `task-completed/2026-06-16_004-multi-repo-foundation.md`
✅ **Milestone 1 (code rewrite) complete** — see `task-completed/2026-06-16_002-milestone-1.md`
✅ **Energy repo pulled & restructured** — see `task-completed/2026-06-18_006-energy-pull-clean-push-restructure.md`
✅ **Ponytail rewrite complete** — 20 files, 2,645 LOC (63% reduction from 7,203). Pipeline+credit 7 files/1,007 LOC, NLP_CV 8 files/598 LOC (modules merged), energy 5 files/1,040 LOC (18→5 files). Building-energy domain refs stripped from energy module. Output: `Active/ponytails/superclean/ponytail/`

## ✅ Milestone 1b — Structural cleanup (complete)

- **1.1** — ✅ Non-code artifacts archived to `repos/credit_scoring/v1/history/artifacts/`
- **1.2** — ✅ Root cleaned: `src/`, `tests/`, `docs/`, `v1/`, `pipeline/`, `config/`, `data/`
- **1.3** — ✅ Completed plans moved from `docs/` to `docs/archive/`
- **1.4** — ✅ `config/` and `data/` seeded with `.gitkeep`
- **1.5** — ✅ AGENTS.md structure map verified (only `pipeline/` vs `upgrades/` mismatch fixed — see M1b commit)

## Milestone 2 — Build core analysis scripts

Build the reusable analysis pipeline that evolves superclean into an omni autonomous analyst:

- **Context extraction** — parse imports, schemas (.info()), docstrings, and structure from notebooks/code
- **Code metrics** — compute SLOC, cyclomatic complexity, dependency counts, cell counts per notebook
- **Data cleaning utilities** — detect and fix missing values, type mismatches, outliers, inconsistent naming
- **Analysis & reporting** — generate structured markdown reports with summaries, tables, and recommendations

## DEV PATH

superclean's purpose: pull repos → clean code + notebooks → build analysis → evolve into a fully autonomous analysis agent.
