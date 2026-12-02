## Goal
- Build job-finder: an autonomous job application pipeline with semantic search (FAISS), local LLM extraction (Ollama), TF-IDF scoring, and HITL application submission.

## Constraints & Preferences
- Already have Ollama + FAISS + Gemma 4 E2B locally — use them, don't suggest alternatives
- Never send CV/cover letter externally — local model + templates only, hard rule enforced in code and tested
- Semantic search for discovery (FAISS + embeddings), TF-IDF for application keyword filling
- Local model (Gemma 4 / miniLM / Phi 4) fills structured schema from unstructured job posts
- Three-table SQLite: raw_offers → offers (cleaned + FeatEng) → applied (tracking)
- Cover letters: templates filled by local model using word occurrence + semantic + personality
- Smart Default profile is fine; Robust if big win with low complexity
- User is on Windows — use pathlib everywhere, avoid FAISS/C++ build tools in smart default
- All artifacts go under `/docs/`: plans, code-reviews, compaction-reports (from `/compact` only), task-completed logs, session-recap
- Automate doc production (write scripts, not hand-crafted markdown) — planned for M11, now done
- Compaction reports are output of `/compact` command only, not manually written

## Progress
### Done (M1-M3 — prior session)
- DB schema, config/CLI, model layer (OllamaClient, FAISSIndex, MiniLMEmbedder, extractor)
- 82 tests, 84% coverage

### Done (This session — M4-M11)
- **M4:** BoardScraper(ABC), Indeed scraper (BS4, robots.txt, 2-5s delay, pagination), `scan_all_boards()` orchestrator, `BOARD_REGISTRY` pattern, `register_board()` decorator, duplicate URL handling via IntegrityError catch. 21 tests.
- **M5:** `src/search.py` — `build_index()` (LEFT JOIN raw→offers, batch embed via MiniLMEmbedder, FAISS index save), `search_offers()` (auto-build if missing, embed query, FAISS search, `SearchResult` dataclass). 13 tests.
- **M6:** `src/processing.py` — `extract_offers(db_path, client)` uses `extract_job_posting()` to pull title/company/location/salary/skills/seniority into offers table. Detects unprocessed via `offers.title IS NULL`. 7 tests.
- **M7:** `src/classify_score.py` — `score_offers(db_path, profile_text)` uses sklearn TfidfVectorizer + cosine_similarity. Updates `offers.tfidf_score` and `offers.score`. 7 tests.
- **M8:** `src/prepare_application.py` — `render_template()` placeholder engine, `discover_templates()`, `select_cv_variant()` via TF-IDF, `prepare_application()` orchestrator, `PrivacyError`. `src/apply.py` — `generate_report()` HITL markdown. 15 tests.
- **M11 (docs automation):** `src/docgen.py` — `write_plan()`, `write_task_log()`, `write_code_review()` with auto-counter and `--dry-run`. 3 CLI scripts in `scripts/`. 10 tests.
- All M4-M11 docs produced: plans, decision trees, dependency graphs, task logs

### Test Progress

| Metric | Start | End |
|--------|-------|-----|
| Tests | 82 | 134 (+52) |
| Coverage | 84% | 93% |
| Failures | 0 | 0 |

### In Progress
- (none)

### Blocked
- (none)

## Key Decisions (This Session)
- **M4 — Board adapter:** ABC from day 1 (not concrete class) — small cost, pays off at 2nd board
- **M4 — v1 boards:** 1 (Indeed) — validate end-to-end pipeline first
- **M4 — Mock approach:** Manual HTML fixtures at `tests/fixtures/indeed/` — zero deps, deterministic
- **M4 — DB engine strategy:** Reuse from `init_db()` for single-engine, in-memory safe, consistent WAL mode
- **M5 — Embedding engine:** MiniLMEmbedder (not Ollama) — local, fast, offline, already cached
- **M5 — Index lifecycle:** On-demand + auto-build on search — simple, caller controls timing
- **M6 — Detection:** `offers.title IS NULL` for unprocessed offers — clean state check, survives re-runs
- **M6 — Failure:** Graceful skip on parse error (JobPosting() defaults → all NULL)
- **M7 — Algorithm:** sklearn TfidfVectorizer (english stop words) + cosine similarity
- **M7 — Normalization:** score = tfidf_score (v1) — direct mapping, can weight with FAISS later
- **M8 — Template engine:** Simple `{key}` replace — Python stdlib, no deps
- **M8 — Privacy:** `PrivacyError` exception — explicit runtime check, testable
- **M11 — Architecture:** Core in `src/docgen.py`, thin CLI scripts — testable core, separate CLI

## Next Steps
- M11 hardening: checkpoint/resume, circuit breaker, loguru, dedup (fuzzy match), scheduling
- M10: Monitoring dashboard (`src/monitor_viz.py`)
- Pipeline integration: wire all stages into single CLI command

## Relevant Files (New This Session)
- `src/boards/__init__.py` — BOARD_REGISTRY, register_board(), get_scraper()
- `src/boards/base.py` — RawOffer dataclass + BoardScraper(ABC)
- `src/boards/indeed.py` — Indeed scraper
- `src/find_offer.py` — scan_all_boards() orchestrator
- `src/search.py` — build_index(), search_offers(), SearchResult
- `src/processing.py` — extract_offers()
- `src/classify_score.py` — score_offers()
- `src/prepare_application.py` — template rendering, CV selection, PrivacyError
- `src/apply.py` — generate_report() HITL report
- `src/docgen.py` — write_plan(), write_task_log(), write_code_review()
- `scripts/write-plan.py`, `scripts/write-task-log.py`, `scripts/write-code-review.py`
- `tests/fixtures/indeed/` — mock HTML fixtures
- `tests/test_boards_base.py`, `test_boards_indeed.py`, `test_find_offer.py`
- `tests/test_search.py`, `test_processing.py`, `test_classify_score.py`
- `tests/test_prepare_application.py`, `test_docgen.py`
- `docs/plans/M4-plan.md`, `M4-decision-tree.md`, `M4-dependency-graph.md`
- `docs/plans/M5-plan.md`, `M5-decision-tree.md`
- `docs/plans/M6-plan.md`, `docs/plans/M7-plan.md`
- `docs/task-completed/2026-06-18_007-m4-ingestion-pipeline.md`
- `docs/task-completed/2026-06-18_008-m5-semantic-search-index.md`
- `docs/task-completed/2026-06-18_009-m6-structured-extraction.md`
- `docs/task-completed/2026-06-18_010-m7-tfidf-scoring.md`
- `docs/task-completed/2026-06-18_011-m8-application-templates.md`
- `docs/task-completed/2026-06-18_012-m11-docs-automation.md`
