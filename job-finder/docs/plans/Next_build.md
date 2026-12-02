# Job-Finder — Next Build

## Core Ethos

**Try to reproduce, normalize and automate as much as possible.**

Every process — plans, compaction reports, task logs, code reviews, decision trees, dependency graphs, gap reports — should be written once, templated, and scripted. The goal is not hand-crafted docs: it's automated artifacts that derive from the code, tests, and decisions already captured in the session.

When a pattern appears twice, extract it. When a report follows a format, script it. When a decision is made, capture it in a machine-readable structure that can produce multiple views (plan, graph, tree, report).

---

## Current

### Priority 0: Refine & Deploy mda-analyst-v2 Agent ✅

**Completed:** 2026-06-18

Cleaned v2 agent file, ran dual-agent adversarial loop (Builder + Sceptic, 2 loops), produced `docs/MDA-v2.md` with 21 consolidated gaps.

### Priority 0b: User Guidance Integration

**User guidance captured in** `Next_build_priority.md`:
- You already have Ollama + FAISS + Gemma 4 E2B → **overrides** v2's "avoid FAISS" conservatism
- **Never send CV/cover letter externally** — local model + templates only
- Semantic search for discovery, TF-IDF for application keyword filling
- Local model (Gemma 4 / miniLM / Phi 4) fills structured schema from unstructured job posts
- Three-table SQLite: `raw_offers` → `offers` (cleaned + FeatEng) → `applied` (tracking)
- Cover letters: templates filled by local model using word occurrence + semantic + personality
- Profiles: Smart Default is fine, Robust if big win without complexity
- **Try to reproduce, normalize and automate as much as possible.**
- All artifacts go under /docs/: plans, code-reviews, compaction-reports, task-completed logs

---

## Task Queue

### P0: M0 — Rebaseline Next_build.md ✅
- Write this task queue. Done.

---

### P1: M1 — SQLite Schema (3 Tables) ✅

**Files:** `src/db/schema.py`, `src/db/connection.py`, `src/db/__init__.py`
**Dependencies:** None (foundational)

Implement the three-table SQLite schema with Alembic migrations:

**Table `raw_offers`:**
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `source_url` TEXT NOT NULL UNIQUE
- `board` TEXT NOT NULL (e.g., "linkedin", "indeed")
- `raw_html` TEXT
- `raw_text` TEXT (HTML-stripped)
- `scraped_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
- `status` TEXT DEFAULT 'pending' (pending / extracted / failed)

**Table `offers`:**
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `raw_id` INTEGER REFERENCES raw_offers(id)
- `title` TEXT
- `company` TEXT
- `location` TEXT
- `salary_min` INTEGER
- `salary_max` INTEGER
- `currency` TEXT DEFAULT 'EUR'
- `description_clean` TEXT
- `skills` JSON (list of extracted skills)
- `seniority` TEXT
- `employment_type` TEXT
- `embedding` BLOB (numpy array of embedding vector)
- `features` JSON (computed feature engineering output)
- `score` REAL
- `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP

**Table `applied`:**
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `offer_id` INTEGER REFERENCES offers(id)
- `cv_variant` TEXT
- `cover_letter_path` TEXT
- `match_score` REAL
- `tfidf_score` REAL
- `applied_at` TIMESTAMP
- `status` TEXT DEFAULT 'pending' (pending / submitted / rejected / interview)
- `outcome` TEXT

**Implementation:**
- SQLite WAL mode for concurrent read/write safety
- `pathlib.Path` for DB path (never hardcoded separators)
- Alembic init with `--init` command: `alembic init migrations`
- Per-offer transaction boundaries (each offer processed in its own transaction)
- Connection context manager for safe resource handling

**Completed:** 2026-06-18 — files created: `src/db/__init__.py`, `src/db/schema.py`, `src/db/connection.py`, Alembic migration at `src/db/migrations/versions/88cb5b7357d1_create_raw_offers_offers_applied_tables.py`. DB path: `~/.job-finder/job-finder.db`. All 3 tables created and migration stamped.

---

### P1: M2 — Config & Bootstrap CLI ✅

**Files:** `src/config.py`, `src/cli/__init__.py`, `.env.template`, `tests/test_config.py`, `tests/test_cli.py`
**Dependencies:** M1

**Implementation:**
- `src/config.py` — `Settings(BaseSettings)` with pydantic-settings, validating `ollama_url` and `ollama_model`, reading from `.env` + env vars, `data_dir` overrideable via `JOB_FINDER_DATA_DIR`, `board_credentials` parsed from `BOARD_*` env vars
- `src/cli/__init__.py` — Typer app with `init` (creates dir + .env.template + runs init_db) and `config` (prints Rich table) commands, `--version` flag
- `.env.template` — template at project root + auto-generated in data dir
- `pyproject.toml` — pytest config, `[project.scripts]` entry point

**Completed:** 2026-06-18 — 24 tests, all passing. Coverage: config 100%, CLI 91%.

**Code Review Status:** 6 issues found (see `docs/code-review/M2-code-review.md`). Resolved in M2.1 below.

---

### P1.5: M2.1 — Fix M2 Code Review Issues ❌

**Code review output:** `docs/code-review/M2-code-review.md`
**Dependencies:** M2

Apply the 6 fixes from code review (ordered by severity):

1. **CRITICAL — Mask board passwords in `_print_config_table`**
   - File: `src/cli/__init__.py`
   - Mask `password`, `token`, `secret`, `api_key` fields with `"****"`

2. **CRITICAL — Fix platform-incompatible test assertion**
   - File: `tests/test_cli.py`
   - Replace `.replace("/", "\\")` with case-insensitive string check

3. **HIGH — Freeze Settings model (immutability)**
   - File: `src/config.py`
   - Add `frozen=True` to `model_config`

4. **HIGH — Pass `db_path` to `init_db()` in init command**
   - File: `src/cli/__init__.py`
   - Change `init_db()` to `init_db(db_path)`

5. **HIGH — Fix `_write_env_template` type annotation**
   - File: `src/cli/__init__.py`
   - `data_dir: str` → `data_dir: Path`

6. **HIGH — Fix test env isolation**
   - File: `tests/conftest.py`
   - Save and restore env vars in `clear_env` fixture, not just pop

**Verification:**
- [ ] `pytest tests/ -v` — all 24+ tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage maintained
- [ ] Manual: `job-finder config` with BOARD_* env vars — passwords masked

**Agent delegation:** code-reviewer for verification, general for fixes

---

### P2: M3 — Local Model Integration Layer ❌

**Files to create:**
- `src/models/__init__.py`
- `src/models/base.py` — abstract model interface + Ollama client wrapper
- `src/models/embeddings.py` — embedding generation (FAISS + sentence-transformers)
- `src/models/extractor.py` — structured field extraction from raw text

**Test files to create:**
- `tests/test_models_base.py`
- `tests/test_models_embeddings.py`
- `tests/test_models_extractor.py`

**Dependencies:** M2 → M2.1 (fixes must be applied first)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M3-code-review.md`, `docs/plans/M3-plan.md`

**Step 1: Verify Ollama connectivity**
- Check `OllamaClient.ping()` returns 200
- List available models via `ollama list`
- If Ollama unavailable, fall back to miniLM sentence-transformers

**Ollama client wrapper (`src/models/base.py`):**
- Verify connectivity to existing Ollama instance (`ollama list` or direct API ping)
- `generate(prompt, model=gemma4)` for text generation — return string
- `embed(text, model=gemma4/miniLM)` for embeddings — return numpy array
- Configurable model selection (Gemma 4 = default, miniLM = fallback)
- Tenacity retries with exponential backoff (3 retries, 2s base delay)
- Timeout: 30s for generate, 10s for embed
- Error handling: raise `ModelUnavailableError` custom exception on failure

**FAISS wrapper (`src/models/embeddings.py`):**
- Load existing FAISS index or create from scratch (empty index)
- `search(query_embedding, k=20) → list[(offer_id, score)]`
- Index file path from config (`settings.data_dir / "faiss.index"`)
- `add(embedding, offer_id)` — upsert support
- `save()` / `load()` methods
- Rebuildable from SQLite embeddings (full rebuild on startup if index missing)

**sentence-transformers (miniLM) fallback:**
- `encode(text) → numpy array` using `all-MiniLM-L6-v2`
- Used when Ollama unavailable or for lighter embedding tasks
- Lazy-load model on first use (not at import time)

**Test-driven development steps:**
1. Write tests for Ollama connectivity check (mock response)
2. Write tests for embed/generate with mock Ollama API
3. Write tests for FAISS search/create/add/rebuild
4. Write tests for sentence-transformers fallback
5. Write tests for tenacity retry behavior on timeout
6. Write tests for error types and messages
7. Implement to pass tests (GREEN)
8. Run `pytest tests/test_models_*.py --cov=src.models --cov-report=term-missing`

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M3-model-layer-plan.md`
- Write decision tree to `docs/plans/M3-decision-tree.md`
- Code review output to `docs/code-review/M3-code-review.md`
- Log completion to `docs/task-completed/`

---

### P3: M4 — Ingestion Pipeline (Scrape → raw_offers) ❌

**Files to create:**
- `src/boards/__init__.py`
- `src/boards/base.py` — abstract `BoardScraper` interface
- `src/boards/indeed.py` — Indeed scraper (first board — static HTML)
- `src/find_offer.py` — orchestrator: scan all boards → store raw

**Test files to create:**
- `tests/test_boards_base.py`
- `tests/test_boards_indeed.py`
- `tests/test_find_offer.py`

**Dependencies:** M1, M2, M2.1 (M3 runs in parallel — no model dependency for scraping)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M4-code-review.md`, `docs/plans/M4-plan.md`

**First board: Indeed** (static HTML, no JS rendering needed)
- `src/boards/indeed.py` — BoardScraper interface implementation
- respects robots.txt, 2-5s random delay, pagination via URL params

**BoardScraper interface (`src/boards/base.py`):**
```python
class BoardScraper(ABC):
    board_name: str  # e.g., "indeed"
    base_url: str

    @abstractmethod
    def search(self, query: str, location: str) -> list[RawOffer]: ...
    @abstractmethod
    def get_detail(self, url: str) -> RawOffer: ...
```

**First board: Indeed**
- Indeed search URLs are static HTML (no JS required for search results)
- Implement `search(query, location)` → yields `RawOffer` namedtuples
- Extract: URL, title, company, location, snippet_text
- Polite delays 2-5s random between requests
- Respect `robots.txt` crawl-delay (parse via `urllib.robotparser`)
- Pagination: URL param `&start=X` (no Playwright needed for v1)
- Store raw HTML → strip to raw text → write to `raw_offers` table

**Orchestrator (`src/find_offer.py`):**
- `scan_all_boards(query, location)` — iterate registered scrapers
- Boards discovered via `src.boards` entry point or registration dict
- Each offer processed in its own transaction (interruption safe)
- Print progress: `[Indeed] page 3 — 15 offers found so far`

**Test-driven development steps:**
1. Write interface tests (abstract base class contract)
2. Write Indeed scraper tests:
   - Mock HTTP responses for search results page
   - Test parsing: empty results, single result, paginated results
   - Test delay timing (verify 2-5s range)
   - Test robots.txt compliance
3. Write orchestrator tests:
   - Test `scan_all_boards` with mock scrapers
   - Test interruption safety (partial write → resume)
4. Implement to pass tests
5. Run `pytest tests/test_board*.py tests/test_find_offer.py --cov=src.boards --cov=src.find_offer`

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M4-ingestion-plan.md`
- Write dependency graph to `docs/plans/M4-dependency-graph.md`
- Code review output to `docs/code-review/M4-code-review.md`
- Log completion to `docs/task-completed/`

---

### P3: M5 — Semantic Search Index ❌

**Files to create:**
- `src/search.py` — `search_offers(query, k=20)` public API

**Test files to create:**
- `tests/test_search.py`

**Dependencies:** M3 (embeddings), M4 (raw data to index)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M5-code-review.md`, `docs/plans/M5-plan.md`

**Implementation:**
- Load raw text from `raw_offers` table (all rows with `status='pending'` or `status='extracted'`)
- Generate embeddings via `src.models.embeddings.embed(text)` (Ollama or miniLM)
- Store embeddings as BLOBs in `offers.embedding` (numpy array serialized via `.tobytes()`)
- Push to FAISS index for fast approximate nearest-neighbor search
- `search_offers(query: str, k: int = 20) → list[(offer_id, score)]`
  - Embed query → FAISS search → return ranked results
- Query from user profile or natural-language search (e.g., "remote React positions")
- FAISS treated as cache: rebuild from SQLite on startup if index missing or stale
- Parallel embedding generation: use `ThreadPoolExecutor` for batch processing

**Test-driven development steps:**
1. Write tests for `search_offers` with mocked embeddings
2. Write tests for FAISS cache rebuild logic
3. Write tests for empty index, single-result, multi-result scenarios
4. Write tests for parallel embedding batch processing
5. Write integration test: seed `raw_offers` → run search → verify results
6. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M5-search-plan.md`
- Log completion to `docs/task-completed/`

---

### P3: M6 — Structured Extraction (raw_offers → offers) ❌

**Files to create:**
- `src/processing.py` — pipeline orchestrator
- `src/extractors/__init__.py`
- `src/extractors/model_extractor.py` — LLM-based field extraction
- `src/extractors/rule_extractor.py` — regex/norm-based enrichment

**Test files to create:**
- `tests/test_processing.py`
- `tests/test_extractors_model.py`
- `tests/test_extractors_rule.py`

**Dependencies:** M3 (local model), M4 (raw data source)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M6-code-review.md`, `docs/plans/M6-plan.md`

**Local model extraction (`src/extractors/model_extractor.py`):**
- Prompt template: "Extract the following fields from this job posting: title, company, location, salary_min, salary_max, required_skills, seniority, employment_type. Return as JSON."
- Pydantic model for output validation (`ExtractedOffer(BaseModel)`)
- On failure: retry once with different temperature (0.3 → 0.7) → flag for manual review
- Log every extraction attempt with model, temperature, success/failure

**Rule-based enrichment (`src/extractors/rule_extractor.py`):**
- Regex salary normalization: hourly → annual (multiply by 2080), weekly → annual (multiply by 52)
- Currency conversion: detect EUR/USD/GBP via `$`, `€`, `£` prefix/suffix
- Location deduplication: normalize "Berlin, Germany" → "Berlin", "Remote" → "remote"
- Seniority level encoding: junior=1, mid=2, senior=3, lead=4, principal=5

**Pipeline orchestrator (`src/processing.py`):**
- `process_raw_offer(raw_id) → offer_id` — full pipeline for one raw offer
- Steps: model extract → rule enrich → feature engineering → write to `offers`
- Feature engineering: skill count, seniority level, location match score against profile
- Transaction boundary per offer (atomic write or skip)
- Batch mode: `process_all_pending() → int` — process all `raw_offers` with `status='pending'`

**Test-driven development steps:**
1. Write Pydantic model tests for `ExtractedOffer` validation
2. Write model extractor tests with mocked Ollama responses
3. Write rule extractor tests (salary normalization, location dedup, seniority encoding)
4. Write processing pipeline tests (full raw→offers flow)
5. Write retry/failure tests (bad model output → retry → flag)
6. Write batch processing tests (multiple raw offers)
7. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write decision tree to `docs/plans/M6-extraction-decision-tree.md`
- Code review output to `docs/code-review/M6-code-review.md`
- Log completion to `docs/task-completed/`

---

### P4: M7 — Scoring (Semantic + TF-IDF Composite) ❌

**Files to create:**
- `src/scoring/__init__.py`
- `src/scoring/semantic.py` — cosine similarity scorer
- `src/scoring/tfidf.py` — TF-IDF keyword density scorer
- `src/scoring/composite.py` — weighted final score
- `src/classify_score.py` — CLI entry point

**Test files to create:**
- `tests/test_scoring_semantic.py`
- `tests/test_scoring_tfidf.py`
- `tests/test_scoring_composite.py`
- `tests/test_classify_score.py`

**Dependencies:** M5 (embeddings for semantic), M6 (cleaned offers)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M7-code-review.md`, `docs/plans/M7-plan.md`

**Semantic scorer (`src/scoring/semantic.py`):**
- Cosine similarity between offer embedding and profile embedding
- Profile embedding computed once from user's ideal role description
- Stored in `offers.score` (0.0–1.0)

**TF-IDF scorer (`src/scoring/tfidf.py`):**
- `scikit-learn TfidfVectorizer` on cleaned descriptions (max_features=5000)
- Frozen corpus: compute IDF once on processed offers, persist to `data_dir / "tfidf.pkl"`
- Prevent score drift — same query gets same score every run
- Keyword density against profile skills (top-20 skills from user profile)
- Stored in `offers.tfidf_score` (0.0–1.0)

**Composite score (`src/scoring/composite.py`):**
- `final_score = semantic_score * w1 + tfidf_score * w2 + structured_match * w3`
- Weights from config YAML: `scoring.weights.semantic`, `scoring.weights.tfidf`, `scoring.weights.structured`
- Default weights: w1=0.5, w2=0.3, w3=0.2
- Structured match: exact-match bonus on location, seniority, employment_type

**Negative filters (applied before scoring):**
- Skip below minimum salary (config: `scoring.min_salary`)
- Remote-only toggle (config: `scoring.remote_only`)
- Exclude specific companies (config: `scoring.excluded_companies`)

**Test-driven development steps:**
1. Write semantic scorer tests (identity, orthogonal, random vectors)
2. Write TF-IDF scorer tests (corpus freeze, keyword density, empty corpus)
3. Write composite score tests (weight math, defaults, edge cases)
4. Write negative filter tests (salary floor, remote-only, company exclusion)
5. Write end-to-end test: seed offers → score → verify ranks
6. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M7-scoring-plan.md`
- Log completion to `docs/task-completed/`

---

### P4: M8 — Application Templates + Local Fill ❌

**Files to create:**
- `src/prepare_application.py` — orchestrator
- `templates/` directory
- `templates/cover_letter_default.md`
- `templates/cover_letter_technical.md`
- `src/cv_selector.py` — CV variant scoring

**Test files to create:**
- `tests/test_prepare_application.py`
- `tests/test_cv_selector.py`
- `tests/test_templates.py`

**Dependencies:** M6 (structured offers), M7 (scores)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M8-code-review.md`, `docs/plans/M8-plan.md`

**Privacy enforced: NO CV/CL sent externally — hard rule in code**
- Must assert this in tests: `test_refuses_external_send`
- Add runtime guard: `if destination.startswith(("http://", "https://")): raise PrivacyError()`

**Templates:**
- User-written cover letter templates with placeholders:
  - `{company}`, `{role}`, `{skills_highlight}`, `{experience_relevant}`
- Stored in `templates/` directory as `.md` files
- Default template provided: `templates/cover_letter_default.md`
- Custom templates discovered by glob: `templates/cover_letter_*.md`

**Local model fill (`src/prepare_application.py`):**
- Word-occurrence analysis: extract top-10 keywords from job post matching user's CV
- Semantic + personality: model rewrites matched keywords into natural prose
- Pydantic validation: ensure no empty placeholders remain after fill
- Fallback: if model unavailable, use keyword stuffing (lower quality but functional)

**CV variant selection (`src/cv_selector.py`):**
- Score each CV variant against the offer (semantic similarity of CV text to job description)
- Pick highest-matching variant
- CV variants discovered in `data_dir / "cv_variants/"` as `.md` or `.pdf` files

**Output:**
- Rendered cover letter (.md) saved to `output/{board}/{offer_id}/cover_letter.md`
- Selected CV path linked in `applied` table
- Match preview: `output/{board}/{offer_id}/preview.md`

**Test-driven development steps:**
1. Write template rendering tests (placeholder replacement, missing placeholder detection)
2. Write local model fill tests (mocked model, keyword extraction, fallback behavior)
3. Write CV selector tests (score computation, variant selection, empty variants)
4. Write privacy guard tests (`test_refuses_external_send`)
5. Write end-to-end test: template + offer → rendered output
6. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M8-templates-plan.md`
- Code review output to `docs/code-review/M8-code-review.md`
- Log completion to `docs/task-completed/`

---

### P5: M9 — HITL Apply Report ❌

**Files to create:**
- `src/apply.py` — HITL reporting engine

**Test files to create:**
- `tests/test_apply.py`

**Dependencies:** M8 (prepared applications)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M9-code-review.md`, `docs/plans/M9-plan.md`

**Implementation:**
- Ranked list of offers with: score, CV chosen, cover letter preview
- Threshold tiers:
  - Score > 85%: "Recommended — ready to submit"
  - Score 60–85%: "Review before applying"
  - Score < 60%: "Archived — low match"
- HTML report at `output/{date}-{board}/applications_ready.html`
  - Bootstrap-styled table (embedded CSS, no external deps)
  - Each row: rank, company, title, score bar, CV variant, cover letter link, action button
- User confirms via CLI prompt → records in `applied` table
  - Confirmed entries get `status='submitted'` in `applied` table
  - Unconfirmed entries stay `status='pending'`
- **No auto-submit in v1** — user applies manually via browser
  - Enforce with test: `test_no_auto_submit` — verify no HTTP POST to external URL

**Test-driven development steps:**
1. Write threshold tier tests (score boundaries, empty list, single offer)
2. Write HTML report generation tests (structure, file creation, no broken links)
3. Write confirmation flow tests (accept, reject, partial confirm)
4. Write `no_auto_submit` guard test
5. Write edge case tests: all offers below 60%, all above 85%, mixed
6. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M9-hitl-plan.md`
- Log completion to `docs/task-completed/`

---

### P5: M10 — Monitor & Dashboard ❌

**Files to create:**
- `src/dashboard.py` — Streamlit dashboard
- `src/monitor_viz.py` — CLI monitoring commands

**Test files to create:**
- `tests/test_dashboard.py` (unit tests for data queries)
- `tests/test_monitor_viz.py`

**Dependencies:** M7 (scoring data) — parallel OK after M7 (doesn't need M8/M9)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M10-code-review.md`, `docs/plans/M10-plan.md`

**Implementation:**

**Dashboard (`src/dashboard.py`):**
- Streamlit app (launch with `--dashboard` flag or `streamlit run src/dashboard.py`)
- Pipeline funnel visualization: URLs scraped → cleaned → scored → applied → outcome
- KPI cards (top row): total offers, average score, top boards, applied count
- Offers table: sortable, filterable by board/score/status
- Score distribution histogram
- Board breakdown pie chart
- Timeline: offers collected over time (line chart)
- `@st.cache_data` (TTL=60s) for DB reads
- Aggregation queries for performance (no full-table scans)

**CLI mode (`src/monitor_viz.py`):**
- `python -m src.monitor_viz stats` — prints pipeline statistics to console (Rich table)
- `python -m src.monitor_viz funnel` — ASCII funnel visualization
- `python -m src.monitor_viz export` — exports pipeline data as JSON to `output/pipeline.json`

**Artifact management:**
- `output/{date}-{board}/` with `metadata.json` per run
- Cleanup: `--max-artifacts 30` to keep last N runs

**Test-driven development steps:**
1. Write DB query tests (aggregation functions, filter logic)
2. Write CLI stat output tests (mock DB, verify table format)
3. Write artifact management tests (create, cleanup, max limit)
4. Write dashboard data function tests (KPI computation, funnel counts)
5. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — all tests pass
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write plan to `docs/plans/M10-dashboard-plan.md`
- Write dependency graph to `docs/plans/M10-dependency-graph.md`
- Code review output to `docs/code-review/M10-code-review.md`
- Log completion to `docs/task-completed/`

---

### P6: M11 — Hardening & Operations ❌

**Files to modify/create:**
- `src/db/connection.py` — checkpoint/resume support
- `src/find_offer.py` — add `--resume` flag
- `src/processing.py` — add checkpoint file logic
- `src/cli/` — add scheduler templates generator
- `scripts/` — automation scripts directory
- `scripts/write-plan.py` — plan doc automation
- `scripts/write-task-log.py` — task-completed log automation
- `scripts/write-code-review.py` — code review report automation

**Dependencies:** M10 (all prior milestones complete)

**Agent delegation:** explore → tdd-guide → code-reviewer → doc-updater

**Doc production:** `docs/code-review/M11-code-review.md`, `docs/plans/M11-plan.md`

**Doc automation (write once, script it):**
- `scripts/write-task-log.py` — generate task-completed/ from template
- `scripts/write-compact-report.py` — generate compaction-report from template
- `scripts/write-code-review.py` — format code-review output to docs/code-review/

**Interruption recovery:**
- Per-offer transactions (already designed in M1 — verify implementation)
- Checkpoint file: `data_dir / ".checkpoint.json"` — records last processed offer ID
- `--resume` flag: skip processed offers, continue from last checkpoint
- Scrape checkpoint: save last scraped page URL, resume from there
- Process checkpoint: save last processed `raw_offers.id`

**Error handling:**
- Tenacity retries on all Ollama/network calls (already in M3 — verify)
- Graceful skip on scrape failures (log warning, continue to next page/offer)
- Circuit breaker: if a board returns 5 consecutive errors, skip it for 1 hour
- Dead letter queue: failed offers moved to `raw_offers.status='failed'` with error message in `raw_offers.raw_text`

**Logging:**
- Structured logging with loguru
- Log file: `data_dir / "job-finder.log"`
- Rotation: 10MB per file, keep 5 backups
- Log levels: DEBUG (per-offer details), INFO (pipeline progress), WARNING (retries, skips), ERROR (failures)
- Grafana/Loki-ready JSON format: `{"time": "...", "level": "INFO", "event": "offer_scraped", "offer_id": 42}`

**Dedup:**
- URL hash dedup (already in schema — `source_url UNIQUE`)
- Fuzzy title+company match via `rapidfuzz` (ratio > 0.85): skip if very similar offer from different URL
- Dedup runs before inserting to `raw_offers`

**Scheduling:**
- Optional Windows Task Scheduler template: `scripts/job-finder-scheduler.xml`
- Optional cron (WSL) template: `scripts/job-finder-cron.template`
- Templates use `python -m src.find_offer` as the action

**Doc production automation (NEW — automate the writing process):**
- `scripts/write-plan.py`:
  - Reads standard plan sections from stdin or YAML frontmatter
  - Creates `docs/plans/{milestone}-{title}-plan.md` with consistent structure:
    - Overview, dependencies, implementation steps, agent delegation table, verification criteria
- `scripts/write-task-log.py`:
  - Prompts for key info: milestone, summary, changes, decisions
  - Writes `docs/task-completed/YYYY-MM-DD_NNN-title.md` in standardized format
  - Auto-increments the counter by scanning existing entries
- `scripts/write-code-review.py`:
  - Reads structured review input (or parses from agent output)
  - Writes `docs/code-review/{milestone}-code-review.md` with:
    - Overall verdict, severity table, remediation order, file-by-file findings
- All scripts accept `--dry-run` flag to preview output without writing

**Test-driven development steps:**
1. Write checkpoint/resume tests (crash mid-pipeline → resume → verify no duplicates)
2. Write circuit breaker tests (5 consecutive failures → board skipped for period)
3. Write dead letter queue tests (failed offer → status='failed' + error message)
4. Write loguru configuration tests (rotation, format, JSON structure)
5. Write dedup tests (exact URL match, fuzzy title+company match)
6. Write scheduler template tests (valid XML, valid cron syntax)
7. Write automation script tests (`--dry-run` flag, correct file output)
8. Write full integration test: full pipeline with interruption → resume → verify data integrity
9. Implement to pass tests

**Verification:**
- [ ] `pytest tests/ -v` — full regression suite passes (all M1–M11 tests)
- [ ] `pytest --cov=src --cov-report=term tests/` — coverage ≥80%
- [ ] Manual: run the module entry point

**Doc production:**
- Write hardening plan to `docs/plans/M11-hardening-plan.md`
- Write full codebase security review to `docs/code-review/M11-security-review.md`
- Write full codebase code review to `docs/code-review/M11-full-review.md`
- Generate `docs/BACKLOG.md` (consolidated task log index)
- Log completion to `docs/task-completed/`

---

## Reference

- `docs/MDA.md` — v1 gap analysis (41 gaps)
- `docs/MDA-v2.md` — v2 gap analysis (21 gaps, dual-agent adversarial)
- `docs/plans/BUILD_PLAN.md` — full build plan with agent workflow summary
- `docs/code-review/` — per-milestone code review outputs
- `.opencode/agents/mda-analyst-v2.md` — v2 gap analysis agent
