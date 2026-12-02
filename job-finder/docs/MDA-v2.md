# Job-Finder — MDA-v2 Analysis

> Dual-agent adversarial analysis (Builder + Sceptic, 2 loops). Produced by mda-analyst-v2.
> **Total gaps: 21** (14 consolidated from v1's 48, + 7 new cross-cutting gaps)

**Generated:** 2026-06-18
**Method:** Agent A (Builder) → Agent B (Sceptic critique) → Agent A (Loop 2 refinement)
**Convergence:** Reached at Loop 2 — no further iteration needed

---

## Key Changes from v1 → v2

| Change | Detail |
|--------|--------|
| **48 gaps → 14 consolidated** | Tightly coupled decisions merged (e.g., scoring + embeddings + weights + profile = one gap) |
| **7 new cross-cutting gaps (M1-M7)** | Platform compatibility, migrations, interruption, cost guardrails, offline mode, dedup, artifacts |
| **Privacy-first architecture** | sentence-transformers default, OpenAI opt-in only (fixes AGENTS.md violation in v1 Gap 17 smart default) |
| **Windows platform awareness** | Platform risk notes per gap — FAISS demoted, Playwright demoted, trafilatura dropped |
| **4-profile format** | MVP / Smart Default / Robust / Max Performance with rationale per gap |

---

## Architecture Dependency Graph

```
                         ┌──────────────────────────────────┐
                         │          WINDOWS OS              │
                         │   (pathlib everywhere!)          │
                         └────────────┬─────────────────────┘
                                      │
  ┌───────────┐    ┌───────────┐     │     ┌───────────┐    ┌───────────┐
  │  Config   │    │   CLI     │     │     │   Tests   │    │Dashboard  │
  │  (Gap 2)  │───▶│  (Gap 13) │     │     │  (Gap 14) │    │ (Gap 10)  │
  └─────┬─────┘    └───────────┘     │     └───────────┘    └───────────┘
        │                            │
        ▼                            │
  ┌───────────┐    ┌───────────┐     │     ┌───────────┐
  │  Scraping │───▶│Extraction │─────┼────▶│  Scoring  │
  │  (Gap 4)  │    │  (Gap 5)  │     │     │  (Gap 6)  │
  └───────────┘    └───────────┘     │     └───────────┘
        │                │           │         │
        ▼                ▼           │         ▼
  ┌───────────┐    ┌───────────┐     │     ┌───────────┐
  │  State    │◀───│  Data     │◀────┼─────│  LLM      │
  │  (Gap 3)  │    │  (Gap 1)  │     │     │  (Gap 7)  │
  └───────────┘    └───────────┘     │     └─────┬─────┘
        │                            │           │
        │                            │           ▼
        │                            │     ┌───────────┐    ┌──────────┐
        │                            │     │  CL Gen   │───▶│Validation│
        │                            │     │  (Gap 9)  │    │ (Gap 12) │
        │                            │     └───────────┘    └──────────┘
        │                            │
        │                            │     ┌───────────┐
        │                            │     │  Submit   │
        │                            │     │  (Gap 8)  │
        │                            │     └───────────┘
        │                            │
        │    ┌───────────────────────────────────────────────┐
        │    │  Cross-Cutting: Migration(M2)                 │
        │    │  Interruption(M3)  Cost(M4)                   │
        │    │  Offline(M5)  Dedup(M6)  Artifacts(M7)        │
        │    └───────────────────────────────────────────────┘
        │                            │
        ▼                            ▼
  ┌───────────┐    ┌────────────────────────────────┐
  │  Adapters │    │   Platform Compatibility       │
  │  (Gap 11) │    │         (M1)                   │
  └───────────┘    └────────────────────────────────┘
```

---

## Tier 1: Core Architecture

---

### Gap 1: Data Layer — Database Engine & Vector Storage

**Upstream:** None (foundational)
**Downstream:** Gaps 2, 3, 6, 9

#### Decision Path

##### Q1: Do we need semantic (vector) search in v1?
- [ ] **YES** — *Why/Because:* Embedding-based scoring (Gap 6) needs vector storage for semantic matching. Higher match quality from day 1.
- [ ] **NO** — *Why/Because:* TF-IDF keyword scoring is sufficient for MVP. Vector search can be added later (sentence-transformers + numpy cosine requires no FAISS).
- *Alternative:* Store sentence-transformers embeddings as SQLite BLOBs, compute cosine similarity in-memory. *Why/Because:* Gets semantic matching without FAISS dependency hell on Windows.

##### Q2: Which database engine?
- [ ] **A) SQLite only** — *Why/Because:* Zero setup, file-based, FTS5 for text search. Perfect for single-user. BUNDLED with Python.
- [ ] **B) SQLite + ChromaDB** — *Why/Because:* Native vector search without server. *BUT:* 200MB extra dep, two stores to sync.
- [ ] **C) PostgreSQL + pgvector** — *Why/Because:* Single DB for relational + vector. *BUT:* Docker install on Windows. Overkill for single-user.
- [ ] **D) SQLite + FAISS** — *Why/Because:* Fast vector search. *BUT:* FAISS on Windows needs C++ build tools or conda. Two stores drift apart silently.

#### Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|:---|:---|:---|:---|
| **MVP** | SQLite + FTS5 | Zero native deps. No vector complexity. | No semantic search. FTS5 handles basic text matching. |
| **Smart Default** | SQLite + FTS5 + numpy cosine (embeddings as BLOBs) | Semantic matching without FAISS. sentence-transformers pip-installs. Vector index rebuilt on startup. | ~300MB PyTorch dep for sentence-transformers. Slower than FAISS at scale. |
| **Robust** | SQLite + FAISS (conda) | Full semantic search. Fast. | Requires conda or MSVC build tools. Index sync layer needed. |
| **Max Performance** | PostgreSQL + pgvector | Scalable, concurrent, vector-native. | Docker on Windows. Overkill for single-user. |

#### Platform Risk
**HIGH** — FAISS on Windows requires MSVC 14+ build tools or conda. sentence-transformers pulls PyTorch (300-500MB) but ships Windows wheels. SQLite is stdlib (zero risk). Smart Default avoids all native build dependencies.

---

### Gap 2: Configuration & Environment

**Upstream:** None
**Downstream:** Gaps 3 (DB config), 7 (LLM keys), all stages

#### Decision Path

##### Q1: Split secrets vs non-secrets config?
- [ ] **YES** — `.env` for secrets + YAML for structured config. *Why/Because:* Industry standard. Secrets gitignored. YAML supports hierarchical config.
- [ ] **NO** — All in `.env`. *Why/Because:* Simpler. *BUT:* Flat key-value can't represent nested site configs.
- *Alternative:* TOML via stdlib `tomllib` (3.11+). *Why/Because:* Cleaner than YAML, no parser dependency.

##### Q2: Python environment strategy?
- [ ] **A) Python 3.12+ venv + pip** — *Why/Because:* Built-in, zero extra tools. Standard.
- [ ] **B) Python + uv** — *Why/Because:* 10-100x faster pip. Lockfile. Single binary.
- [ ] **C) Python + Poetry** — *Why/Because:* Full dependency resolution. Growing ecosystem.
- *Alternative:* Start with venv, switch to uv if slow deps become a problem. *Why/Because:* Zero setup cost, no lock-in.

##### Q3: First-run bootstrapping?
- [ ] **YES** — `job-finder init` CLI creates `.env` template + YAML config + directory structure. *Why/Because:* Zero-guesswork setup. User runs one command.
- [ ] **NO** — User creates files manually per README. *Why/Because:* Simpler code. *BUT:* Frustrating first-run experience.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | .env only + venv + manual README | Fastest setup. One file. |
| **Smart Default** | .env + YAML (`yaml.safe_load`) + uv + `init` CLI | Clean separation. No RCE vector. Bootstrap automation. |
| **Robust** | .env + YAML + Pydantic Settings + Poetry | Type-safe config. Full dep resolution. |
| **Max Performance** | .env + YAML + Pydantic + uv + schema validation | Validated config structure. Fast installs. |

#### Platform Risk
**LOW** — uv on Windows occasionally struggles with native packages (chromadb, hnswlib). Bootstrap script needs `.ps1` AND `.sh`. Use Python-based `init` CLI instead of shell scripts for cross-platform.

---

### Gap 3: State Management & Pipeline Orchestration

**Upstream:** Gap 1 (DB engine)
**Downstream:** All pipeline stages

#### Decision Path

##### Q1: Independent CLI stages or single orchestrator?
- [ ] **YES (independent CLIs)** — Each `src/*.py` runs standalone, reads/writes DB. *Why/Because:* Debuggable, restartable, testable in isolation.
- [ ] **NO (single runner)** — `run.py` imports and calls each stage in sequence. *Why/Because:* Simpler orchestration. No shell scripting.
- *Alternative:* Both — each module standalone + `runner.py` that orchestrates them. *Why/Because:* Best of both.

##### Q2: How does data flow between stages?
- [ ] **A) DB as message bus** — Stage 1 writes DB, Stage 2 reads. Status column per row. *Why/Because:* Decoupled. Restartable.
- [ ] **B) In-memory pipeline** — Single process, sequential function calls. *Why/Because:* Fast. No serialization.
- [ ] **C) File-based staging** — JSON/Parquet per stage. *Why/Because:* Inspectable. Parallelizable.

##### Q3: How to handle concurrent read/write (SQLite)?
- [ ] **WAL mode + timeout=5** — Allows concurrent reads during writes. *Why/Because:* Prevents `database is locked` errors.
- [ ] **Per-offer transactions** — Each offer processed in its own transaction. *Why/Because:* Ctrl+C mid-pipeline doesn't lose partial work.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | Single runner, in-memory, no WAL | Fastest. All-or-nothing execution. |
| **Smart Default** | Independent CLIs + runner + DB-as-bus + WAL mode + per-offer transactions | Flexible. Debttable. Restartable. Safe from interruption. |
| **Robust** | Smart Default + checkpoint file + `--resume` flag | Resume from last completed stage. |
| **Max Performance** | CLI + runner + checkpoints + async queue | Decoupled workers. Full resilience. |

#### Platform Risk
**LOW** — SQLite WAL mode works identically on Windows. Paths in DB must use `pathlib.Path` — never hardcoded `\`. Startup overhead per CLI call ~2-5s on both platforms.

---

## Tier 2: Data Acquisition

---

### Gap 4: Scraping Stack & Anti-Detection

**Upstream:** None
**Downstream:** Gap 5 (extraction), all downstream data

#### Decision Path

##### Q1: Static HTTP or browser automation?
- [ ] **YES (requests + BeautifulSoup)** — *Why/Because:* Fastest, lightest, simplest. Handles ~60% of job boards (static HTML).
- [ ] **NO (Playwright)** — *Why/Because:* Handles JS-rendered pages. Auto-wait. *BUT:* 300MB Chromium download. Corporate Windows may block browser installs.
- *Alternative:* Hybrid — requests for known-static sites, Playwright opt-in per-board config. *Why/Because:* Best performance, progressive investment.

##### Q2: Anti-detection strategy?
- [ ] **A) Polite defaults** — Random delays 2-5s, respect `robots.txt`. *Why/Because:* Good enough for MVP. Free. Zero setup.
- [ ] **B) Stealth mode** — `playwright-stealth` or fingerprint spoofing. *Why/Because:* Harder to detect. *BUT:* Arms race with anti-bot vendors.
- [ ] **C) Proxy rotation** — Residential proxies. *Why/Because:* Best protection. *BUT:* Costs $2-10/GB.

##### Q3: Cloudflare detection bypass?
- [ ] **A) Accept limitation** — Skip sites with Cloudflare Turnpike/ WAF. *Why/Because:* No solving cost. These are minority of boards.
- [ ] **B) 2Captcha / Capsolver** — API-based solving (~$1/1000). *Why/Because:* Covers all sites. *BUT:* Cost, sends data to third party.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | requests + BS4 + polite delays | Zero browser deps. 60% of boards work. |
| **Smart Default** | requests + BS4 (default) + Playwright opt-in per-board | Document which boards need JS. Install Playwright on demand. |
| **Robust** | Playwright + stealth + proxy fallback | Full coverage. Captures dynamic boards. |
| **Max Performance** | Hybrid + adaptive rate limiting + Playwright cloud rendering | Optimal speed per site. No local browser. |

#### Platform Risk
**CRITICAL** — Playwright downloads 300MB Chromium. Corporate Windows blocks unapproved EXEs. Playwright requires admin rights in some orgs. Alternative: use requests+BS4 for v1 (no browser at all). Cloudflare Turnpike detection bypass requires dedicated proxy regardless of platform.

---

### Gap 5: Text Extraction & Entity Parsing

**Upstream:** Gap 4 (scraping stack)
**Downstream:** Gap 6 (scoring data quality)

#### Decision Path

##### Q1: Rule-based or LLM-based extraction?
- [ ] **YES (rule-based)** — BeautifulSoup selectors + regex. *Why/Because:* Fast, free, deterministic. Handles 80%+ of well-structured listings.
- [ ] **NO (LLM-based)** — LLM extracts all fields from raw text. *Why/Because:* Adapts to any layout. *BUT:* Cost, latency, unpredictable output.
- *Alternative:* Rule-based for known sites + LLM fallback for unknowns. *Why/Because:* Best accuracy/cost ratio.

##### Q2: Entity extraction approach?
- [ ] **A) Regex + keyword lists** — Custom patterns for skills, salary, location. *Why/Because:* Fast. Predictable. Zero ML deps. Handles ~90% of salary formats.
- [ ] **B) Readability-lxml + regex** — Main content extraction + structured fields. *Why/Because:* Better than Trafilatura for job listings (Trafilatura is designed for news articles).
- [ ] **C) spaCy NER** — Entity recognition for skills, orgs, locations. *Why/Because:* Handles variants ("Sr SWE" vs "Senior Software Engineer"). *BUT:* 12-600MB model download.
- [ ] **D) LLM structured extraction** — Best accuracy. *BUT:* Cost, latency.

##### Q3: PDF job descriptions?
- [ ] **YES** — Add PyMuPDF/pdfplumber as opt-in dep. *Why/Because:* Some boards host PDF JD's.
- [ ] **NO** — Skip PDF boards. *Why/Because:* Rare. Extra dep for edge case.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | regex + BS4 selectors | 90% salary extraction. Zero ML deps. |
| **Smart Default** | readability-lxml + regex (primary) + spaCy NER opt-in | Layered extraction. spaCy adds entity recognition when needed. |
| **Robust** | Readability + spaCy + LLM fallback | Three-tier. Adapts to any layout. |
| **Max Performance** | LLM extraction for all jobs + regex validation pass | Maximum accuracy. Validation catches LLM errors. |

#### Platform Risk
**LOW** — All extraction libraries are pure Python. spaCy model downloads are platform-agnostic (12MB for `en_core_web_sm`). No build tools needed.

---

## Tier 3: Matching & Intelligence

---

### Gap 6: Scoring Architecture

**Upstream:** Gap 1 (embedding vectors), Gap 5 (extraction quality)
**Downstream:** Gap 8 (application thresholds)

#### Decision Path

##### Q1: Semantic (embedding) or lexical (TF-IDF) scoring?
- [ ] **YES (semantic)** — Embeddings + cosine similarity. *Why/Because:* Understands synonyms. Higher match quality.
- [ ] **NO (lexical)** — TF-IDF or BM25. *Why/Because:* Zero ML deps. Transparent. *BUT:* Term-based — misses semantic relationships.
- *Alternative:* Hybrid — both scores blended via configurable weights. *Why/Because:* Best of both.

##### Q2: How to prevent score drift?
- [ ] **Frozen IDF corpus** — Compute TF-IDF once on seed corpus, freeze it. *Why/Because:* Stable scores across runs. Re-compute only when user explicitly re-indexes.
- [ ] **Dynamic corpus** — IDF changes with each batch. *Why/Because:* Reflects actual data. *BUT:* Historical scores become incomparable.

##### Q3: Profile representation?
- [ ] **A) Structured fields** — Skills list, years exp, location, salary target. *Why/Because:* Explicit, queryable, map directly to DB.
- [ ] **B) Free-text profile + embedding** — Rich representation. *Why/Because:* Semantic matching works naturally. *BUT:* Harder to extract specific fields.
- [ ] **C) Hybrid: structured + embedding** — Filter by structured, score by semantic. *Why/Because:* Best accuracy.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | BM25 + structured profile fields | Simple. Works with 10+ listings. No ML deps. |
| **Smart Default** | TF-IDF (frozen corpus) + BM25 + structured fields + configurable weights | Stable scores from first run. No drift. |
| **Robust** | sentence-transformers + cosine similarity + hybrid profile | Semantic matching. Best accuracy. |
| **Max Performance** | Composite: embedding + TF-IDF + structured + cross-encoder re-ranker | Maximum accuracy. Self-tuning. |

#### Platform Risk
**LOW** — scikit-learn ships Windows wheels. TF-IDF fitting on 50-200 docs takes < 1s. sentence-transformers requires PyTorch (300-500MB) but ships Windows wheels. Make opt-in if not needed for scoring.

---

### Gap 7: LLM & Embedding Provider Strategy

**Upstream:** Gap 2 (API keys in config)
**Downstream:** Gap 9 (cover letter quality), Gap 5 (LLM extraction option)

> **⚠️ PRIVACY NOTICE:** The project's AGENTS.md states "All processing local by default" and "External API calls only with explicit user configuration." Any smart default that sends CV + job history to a third-party API violates this policy. **Local-first is not optional — it is a project rule.**

#### Decision Path

##### Q1: Local models or cloud APIs?
- [ ] **YES (local)** — sentence-transformers (embeddings) + Ollama (cover letters via WSL2). *Why/Because:* Complies with AGENTS.md privacy policy. Free. Works offline.
- [ ] **NO (cloud)** — OpenAI embeddings + GPT-4o mini. *Why/Because:* Better models. Faster. *BUT:* Requires explicit user opt-in. Sends CV data to third party.
- *Alternative:* sentence-transformers for embeddings (local, pip-installable) + OpenAI for cover letters (opt-in, with privacy warning). *Why/Because:* Embeddings stay local. Cover letters get quality when user consents.

##### Q2: Single provider or fallback chain?
- [ ] **A) Single provider** — Pick one, use for everything. *Why/Because:* Simpler code. One API.
- [ ] **B) Primary + fallback** — Ollama primary, OpenAI fallback (if Ollama down). *Why/Because:* Graceful degradation.
- [ ] **C) OpenRouter** — Single API for all providers. *Why/Because:* Easy model switching. *BUT:* Third-party dependency, margin on costs.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | sentence-transformers (embs) + template cover letters | Zero external API calls. Fully local. Complies with AGENTS.md. |
| **Smart Default** | sentence-transformers + Ollama/WSL2 (CL gen) | Privacy-first. Local generation. Embeddings pip-installable. |
| **Robust** | sentence-transformers + Ollama + OpenAI opt-in (with privacy warning) | Explicit user consent for API calls. |
| **Max Performance** | OpenAI for everything (explicitly configured) + response caching | Best quality. Cache eliminates repeat costs. |

#### Platform Risk
**HIGH** — Ollama on Windows requires WSL2. WSL2 has known memory issues (Vmmem process eating RAM). Recommend `[wsl2]\nmemory=4GB` in `.wslconfig`. sentence-transformers pip-installs PyTorch on Windows natively (no WSL). For users who can't run Ollama: GPT-4o mini is the fallback but MUST require explicit `OPENAI_API_KEY` in config with privacy acknowledgment.

---

## Tier 4: Application Pipeline

---

### Gap 8: Application Method & Thresholds

**Upstream:** Gap 6 (scoring), Gap 7 (LLM for cover letters)
**Downstream:** Gap 10 (status tracking)

#### Decision Path

##### Q1: Auto-apply or human-in-the-loop?
- [ ] **YES (auto-apply)** — System submits automatically for high-scoring jobs. *Why/Because:* Full automation — the project's purpose.
- [ ] **NO (HITL report)** — System produces report, user decides and applies manually. *Why/Because:* Zero risk. No ethical gray area.
- *Alternative:* Auto-apply for scores > 85%, HITL review for 60-85%, archive < 60%. *Why/Because:* Balanced.

##### Q2: Submission method for v1?
- [ ] **A) HITL report only** — Generated report (HTML/markdown) with scored offers, best CV, cover letter. User opens and applies. *Why/Because:* Zero integration complexity. Fastest to ship.
- [ ] **B) Email submission (opt-in, v2+)** — SMTP-based. *Why/Because:* Automatable. *BUT:* 2-hour SMTP setup. Spam risk. Credential storage risk.
- [ ] **C) Playwright click-based** — Auto-fill web forms. *Why/Because:* Official submission channel. *BUT:* Fragile. Ethical gray area. High maintenance.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | HITL report only | Fastest path to value. Zero ethical concerns. |
| **Smart Default** | HITL report + ranked list with CV + cover letter previews | User reviews and applies manually. No SMTP complexity. |
| **Robust** | HITL + email submission (opt-in SMTP) | Automated submission when user configures. |
| **Max Performance** | Auto-apply (email + Playwright) + configurable thresholds | Maximum automation. User sets risk tolerance. |

#### Platform Risk
**LOW** — SMTP via smtplib works identically on Windows. `.env` creds should be restricted via `icacls` on Windows.

---

### Gap 9: Cover Letter Generation

**Upstream:** Gap 7 (LLM provider)
**Downstream:** Gap 8 (application content)

#### Decision Path

##### Q1: Template-driven or fully LLM-generated?
- [ ] **YES (template + LLM fill)** — Fixed structure, LLM fills sections. *Why/Because:* Predictable quality. User trusts the format.
- [ ] **NO (full LLM generation)** — "Write a cover letter for this job." *Why/Because:* Most flexible. *BUT:* Unpredictable structure. Quality varies.
- *Alternative:* User writes template, LLM executes. *Why/Because:* Maximum user control.

##### Q2: What context does the LLM receive?
- [ ] **A) Job title + company only** — Fast, cheap. *BUT:* Generic letters.
- [ ] **B) JD + selected CV variant** — Highly contextual. Tailored.
- [ ] **C) JD + CV + company research** — Maximum personalization. *BUT:* Slow, expensive.

##### Q3: How to prevent hallucination?
- [ ] **Pydantic output validation** — Validate structured fields match expected schema.
- [ ] **"Does CV support this?" check** — NER overlap between generated CL and CV. Flag claims not supported by CV.
- [ ] **No validation (user reviews)** — Simplest. User catches errors manually.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | Template + fill-in-blanks | Zero hallucination risk. No LLM needed. |
| **Smart Default** | Template + LLM refinement + Pydantic validation + CV-fact check | Tailored. Quality-gated. Fact-checked. |
| **Robust** | Template + LLM + fact-check + style check + version compare | Production quality. |
| **Max Performance** | Multi-LLM: template → refinement → fact-check → style polish | Specialized models per task. |

#### Platform Risk
**NONE** — Hallucination is model-dependent, not platform-dependent. Validation via Pydantic works cross-platform.

---

## Tier 5: Monitoring & Operations

---

### Gap 10: Dashboard & KPIs

**Upstream:** Gap 1 (DB schema), Gap 3 (state management)
**Downstream:** User experience

#### Decision Path

##### Q1: Web dashboard or CLI?
- [ ] **YES (web)** — Streamlit. *Why/Because:* Visual. Interactive. Python-native.
- [ ] **NO (CLI + plots)** — `python -m src.monitor_viz` prints tables + charts. *Why/Because:* Zero web infra. Good for solo user.
- *Alternative:* Both — CLI by default, `--dashboard` flag for Streamlit.

##### Q2: Performance considerations?
- [ ] **`@st.cache_data`** — Cache DB reads. *Why/Because:* Prevents 3-10s lag on each interaction.
- [ ] **Aggregation queries** — Pre-aggregate data points. *Why/Because:* Streamlit with 10K+ raw points is unusably slow.
- [ ] **Session state** — Persist loaded data across interactions. *Why/Because:* Avoid re-fetch on button click.

##### Q3: Which KPIs for MVP?
- [ ] **A) Pipeline funnel** — URLs → Processed → Scored → Applied. *Why/Because:* Shows conversion. Simple.
- [ ] **B) Funnel + score distribution** — Jobs at each score tier. *Why/Because:* Pipeline health.
- [ ] **C) Funnel + score + source performance** — Which boards produce best matches. *Why/Because:* Actionable.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | CLI + funnel KPIs | Zero web infra. Fastest. |
| **Smart Default** | Streamlit + `@st.cache_data` + aggregation + funnel + score distribution | Interactive. Performant. Python-native. |
| **Robust** | Streamlit + cached queries + session state + all KPIs + time-series | Comprehensive analytics. |
| **Max Performance** | FastAPI + React dashboard | Production-grade. Full interactivity. |

#### Platform Risk
**LOW** — Streamlit dies when terminal closes (CLI mode). Document using VS Code terminal or `streamlit run dashboard.py &`. All deps are pure Python.

---

## Tier 6: Architecture & Quality

---

### Gap 11: Site Adapter Pattern — Job Board Abstraction

**Upstream:** Gap 4 (scraping stack)
**Downstream:** All Stage 1 implementation

#### Decision Path

##### Q1: Single scraper or per-board adapters?
- [ ] **YES (adapters)** — Each board = class implementing `fetch()`, `parse()`, `paginate()`. *Why/Because:* Clean separation. Easy to add/remove.
- [ ] **NO (config-driven single scraper)** — One scraper reads selectors from YAML. *Why/Because:* Less code. *BUT:* Config becomes complex for custom behavior.
- *Alternative:* Concrete class for v1's 1 board. Extract adapter interface when adding 2nd board. *Why/Because:* Avoids YAGNI.

##### Q2: How many boards for v1?
- [ ] **A) 1 board** — Pick one: LinkedIn, Indeed, or specialized. *Why/Because:* Validate the pipeline end-to-end.
- [ ] **B) 2-3 boards** — Test the adapter pattern. *Why/Because:* Cross-board data diversity.
- [ ] **C) 5+ boards** — Maximum coverage. *WHY/Because:* Massive upfront effort.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | 1 board, concrete class | Fastest path. No abstraction overhead. |
| **Smart Default** | 1 board, concrete class with documented interface | Architecture documented. Extract to adapter pattern when adding 2nd board. |
| **Robust** | Abstract base class + 2-3 concrete adapters | Tested abstraction. Cross-board data. |
| **Max Performance** | Plugin system with hot-reload + 5+ adapters | Extreme extensibility. |

#### Platform Risk
**NONE** — Pure Python abstraction design.

---

### Gap 12: LLM Output Validation & Reliability

**Upstream:** Gap 7 (LLM provider)
**Downstream:** Gap 9 (cover letter quality)

#### Decision Path

##### Q1: Validate LLM outputs?
- [ ] **YES** — Schema validation (Pydantic) for structured outputs. Grammar/style check for narrative. *Why/Because:* Catches bad outputs before they reach user.
- [ ] **NO** — Trust the LLM. User reviews. *Why/Because:* Simpler. *BUT:* Silent failures degrade pipeline.
- *Alternative:* Validate structured outputs (cheap, reliable). Trust narrative outputs (subjective).

##### Q2: How many retries on failure?
- [ ] **A) 1 retry** — Same prompt, different temperature. *Why/Because:* Most transient failures resolved on first retry.
- [ ] **B) 2 retries + escalation** — temp=0 first, different prompt second, skip+log third. *Why/Because:* More robust. Logged skips so user knows.
- [ ] **C) 3 retries + fallback model** — Full resilience chain.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | No validation. User reviews everything. | Simplest. Zero validation code. |
| **Smart Default** | Schema validation + 2 retries + escalate (temp=0 → different prompt → skip+log) | Catches format errors. Handles transient failures. User knows what was skipped. |
| **Robust** | Schema validation + 3 retries + fallback model + quality check | Maximum resilience. |
| **Max Performance** | Full validation + grammar check + A/B comparison | Data-driven quality optimization. |

#### Platform Risk
**NONE** — Retry logic (tenacity) and validation (Pydantic) are cross-platform.

---

### Gap 13: Pipeline CLI & User Interface

**Upstream:** Gap 3 (state management)
**Downstream:** User interaction model

#### Decision Path

##### Q1: Single `run.py` or CLI with subcommands?
- [ ] **YES (subcommands)** — `job-finder scrape`, `job-finder process`, `job-finder score`. *Why/Because:* Flexible. Each stage invokable independently.
- [ ] **NO (single runner)** — `python run.py`. *Why/Because:* Simplest. *BUT:* No per-stage control.
- *Alternative:* CLI with `--stage` flag: `run.py --stage scrape`. *Why/Because:* Compromise.

##### Q2: Which CLI framework?
- [ ] **A) argparse** — Stdlib. No dependency. *Why/Because:* Built-in. *BUT:* Windows `--` flag edge cases.
- [ ] **B) typer** — Modern. Type-hint based. Windows-friendly. *Why/Because:* Handles `--` correctly. Auto-generates help.
- [ ] **C) click** — Mature. Large ecosystem. *Why/Because:* Battle-tested.

##### Q3: Progress indication?
- [ ] **rich** — Multi-stage progress bars. Colorized output. *Why/Because:* Professional UX. VT sequences work on Windows 10 1903+.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | argparse + print statements | Stdlib only. Zero deps. |
| **Smart Default** | typer + rich progress + `--json` output | Modern CLI. Progress bars. Machine-readable output. |
| **Robust** | typer + rich + configurable verbosity + shell completions | Production-ready CLI. |
| **Max Performance** | typer + rich + completions (bash/zsh/powershell) + `--watch` mode | Dev UX excellence. |

#### Platform Risk
**LOW** — typer generates PowerShell completions natively. rich uses VT sequences — Windows 10 1903+ supports this. Old Windows falls back to plain text. argparse has `--` handling edge cases on Windows — use typer/click instead.

---

### Gap 14: Test Strategy

**Upstream:** All gaps
**Downstream:** Code change confidence

#### Decision Path

##### Q1: What test levels for v1?
- [ ] **A) Unit tests only** — Pure functions (extractors, parsers, score computation). *Why/Because:* High value. Deterministic. Fast.
- [ ] **B) Unit + mocked LLM** — Mock API responses for LLM-dependent code. *Why/Because:* Fast regression catch without API costs.
- [ ] **C) Unit + mocked + VCR recordings** — Recorded HTTP responses for scraper tests. *Why/Because:* Realistic without flakiness.
- [ ] **D) All of the above + integration smoke tests** — Opt-in tests against real services. *Why/Because:* Maximum confidence. *BUT:* Slow, flaky, costs money.

##### Q2: How to test scraping code (inherently non-unit-testable)?
- [ ] **VCR.py cassettes** — Record real HTTP responses once, replay in tests. *Why/Because:* Deterministic scraper tests. Recorded data doesn't change.
- [ ] **Fixture HTML files** — Hand-crafted HTML snippets. *Why/Because:* Full control. Tests specific edge cases.
- [ ] **No scraper tests (integration-only)** — Test scraper only in manual E2E. *Why/Because:* Too brittle for automated testing.

#### Profiles

| Profile | Recommendation | Why / Because |
|:---|:---|:---|
| **MVP** | Manual testing only | Zero test code. Fastest to write. High risk. |
| **Smart Default** | Unit tests (extraction + scoring) + mocked LLM + VCR scraper fixtures | Catches logic bugs. Deterministic. Realistic scraper tests. |
| **Robust** | Smart Default + opt-in integration smoke tests + coverage 80% | Comprehensive. Real API checks. |
| **Max Performance** | All levels + CI + E2E with real scrape + LLM smoke tests | Maximum confidence. |

#### Platform Risk
**LOW** — pytest runs identically on Windows. File paths in fixtures must use `pathlib.Path`. VCR cassettes (YAML) are cross-platform.

---

## Tier 7: Cross-Cutting Concerns (New in v2)

---

### Gap M1: Windows Platform Compatibility

**Criticality:** CRITICAL
**Scope:** Every component

This meta-gap spans all others. Every dependency and tool choice must be validated on Windows.

#### Key Windows Risk Items

| Component | Risk | Mitigation |
|-----------|------|------------|
| **FAISS** | C++ build tools or conda required | Use sentence-transformers + numpy cosine instead |
| **Ollama** | Requires WSL2 (memory issues) | Document WSL2 setup. Recommend sentence-transformers for v1 |
| **Playwright** | 300MB Chromium download. Corporate block | requests+BS4 default. Playwright opt-in per-board |
| **PyTorch** | Ships Windows wheels (CPU-only without CUDA) | CPU-only default. No CUDA needed for embeddings |
| **uv** | Rare native package issues | Fallback to pip for problematic packages |
| **Bootstrap** | `.sh` doesn't run on Windows | Provide `.ps1` or Python-based `init` CLI |
| **Paths** | `\` vs `/` | Use `pathlib.Path` everywhere. Never hardcode separators |

**Platform note:** This document uses `pathlib.Path` conventions throughout. All file operations must use `pathlib`.

---

### Gap M2: Data Migration & Schema Evolution

**Criticality:** HIGH
**Scope:** Gap 1 (DB schema)

#### Decision Path

##### Q1: Will schema change before v1.0?
- [ ] **YES** — Alembic + migration scripts from day 1. *Why/Because:* Zero data loss on schema changes.
- [ ] **NO** — Manual migration on schema change. *Why/Because:* Single user. Data is re-scrapeable.

#### Profiles

| Profile | Recommendation |
|:---|:---|
| **MVP** | No migration infra — recreate DB on breaking change |
| **Smart Default** | Alembic with `--init` on first run. Versioned migrations. |
| **Robust** | Alembic + versioned migrations + rollback |
| **Max Performance** | Alembic + auto-migration detection + CI check |

---

### Gap M3: Pipeline Interruption & Recovery

**Criticality:** HIGH
**Scope:** Gap 3 (state management)

#### Decision Path

##### Q1: Can the pipeline survive Ctrl+C/crash mid-run?
- [ ] **YES** — Per-offer transactions + checkpoint file + `--resume` flag. *Why/Because:* No data loss. Resume from last checkpoint.
- [ ] **NO** — Full re-scrape on restart. *Why/Because:* Simpler. *BUT:* Wasted work.

#### Profiles

| Profile | Recommendation |
|:---|:---|
| **MVP** | Per-offer DB commit + log output (partial data preserved, manual resume) |
| **Smart Default** | Per-offer commit + checkpoint file + `--resume` flag |
| **Robust** | Per-offer commit + checkpoint + SIGINT handler + cleanup |
| **Max Performance** | Per-offer commit + checkpoint + SIGINT + DB rollback on crash |

---

### Gap M4: LLM Cost Guardrails

**Criticality:** HIGH
**Scope:** Gap 7 (LLM provider), Gap 5 (LLM extraction)

#### Decision Path

##### Q1: Using paid LLM API?
- [ ] **NO (local)** — Cost guardrails optional.
- [ ] **YES** — Max spend per run + token budget + dry-run mode REQUIRED. *Why/Because:* Prevent surprise bills.
- [ ] **YES, heavy use** — Per-run budget + lifetime budget + email alert.

#### Profiles

| Profile | Recommendation |
|:---|:---|
| **MVP** | `max_spend` config value + error on exceed |
| **Smart Default** | `max_spend` + `max_tokens` + dry-run mode (preview cost before running) |
| **Robust** | Per-run budget + per-job budget + accumulated cost log |
| **Max Performance** | Budget alerts + auto-pause + notification |

---

### Gap M5: Offline/Degraded Mode

**Criticality:** MEDIUM
**Scope:** All pipeline stages

#### Decision Path

##### Q1: What works without internet?
- [ ] **Local scoring + cached data** — Features that don't need internet work.
- [ ] **Full local pipeline** — Everything works offline (requires local LLM).
- [ ] **Fail fast** — Assume internet. Clear error message.

#### Profiles

| Profile | Recommendation |
|:---|:---|
| **MVP** | Fail fast with clear error |
| **Smart Default** | Graceful degradation: local scoring + cached data work. Scrape/extract skip. |
| **Robust** | Full local pipeline (local LLM + embeddings) |
| **Max Performance** | Offline + queued online tasks for next connection |

---

### Gap M6: Multi-Board Orchestration & Dedup

**Criticality:** MEDIUM
**Scope:** Gap 4 (scraping), Gap 11 (adapters)

#### Decision Path

##### Q1: Same jobs on multiple boards?
- [ ] **YES** — URL dedup + fuzzy title+company match (rapidfuzz). *Why/Because:* Catches most cross-board duplicates.
- [ ] **NO (1 board)** — Simple URL hash dedup. *Why/Because:* No cross-board issues with single source.

#### Profiles

| Profile | Recommendation |
|:---|:---|
| **MVP** | URL-based dedup only |
| **Smart Default** | URL dedup + fuzzy title+company match |
| **Robust** | URL + fuzzy + location + date range + manual merge UI |
| **Max Performance** | ML dedup + auto-merge + confidence scoring |

---

### Gap M7: Output Artifact Management

**Criticality:** MEDIUM
**Scope:** Generated files (cover letters, reports, exports)

#### Decision Path

##### Q1: Organized output directory?
- [ ] **YES** — `output/{date}-{board}/` with metadata.json per run. *Why/Because:* Organized. Findable. Historical.
- [ ] **NO** — `./job-data/` flat directory. *Why/Because:* Simpler.

#### Profiles

| Profile | Recommendation |
|:---|:---|
| **MVP** | `./job-data/` flat directory |
| **Smart Default** | `output/{date}-{board}/` with metadata.json per run |
| **Robust** | Smart Default + symlinks to latest + cleanup policy |
| **Max Performance** | Cloud storage + local cache + lifecycle management |

---

## Consolidated Smart Default Path

For a **Windows solo dev with privacy-first requirements**, the recommended default path is:

```
1. Platform:     pathlib everywhere, .ps1 bootstrap, avoid FAISS/Ollama/WSL deps
2. Data:         SQLite + FTS5 + numpy cosine vectors (sentence-transformers)
3. Config:       .env + YAML (safe_load) + uv + `init` CLI
4. State:        WAL mode + per-offer transactions + DB-as-bus + independent CLIs
5. Scraping:     requests+BS4 (default) + Playwright opt-in per-board config
6. Extraction:   readability-lxml + regex primary + spaCy NER opt-in
7. Scoring:      TF-IDF (frozen corpus) + BM25 + structured profile + configurable weights
8. LLM:          sentence-transformers (local pip) + Ollama (WSL2, optional)
                 → OpenAI GPT-4o mini: explicit opt-in with privacy warning
9. Cover Letter: Template + LLM fill + Pydantic validation + CV-fact check
10. Application: HITL report only (v1). Email = v2.
11. Dashboard:   Streamlit + @st.cache_data + aggregation queries
12. CLI:         typer + rich progress + --json output
13. Adapters:    1 board, concrete class. Extract interface when adding 2nd.
14. Tests:       Unit + mocked LLM + VCR fixtures + opt-in smoke
15. Migrations:  Alembic init on first run
16. Interrupt:   Per-offer commit + checkpoint + --resume
17. Cost:        max_spend + dry-run mode (no cost if local-only)
18. Artifacts:   output/{date}-{board}/ with metadata.json
```

---

## Loop Convergence Summary

| Loop | Agent | Output | Quality |
|------|-------|--------|---------|
| **1** | A (Builder) | 14 gaps from v1's 48. Smart defaults for shipping velocity. | Missed 7 cross-cutting gaps. Privacy violation in Gap 7. No Windows awareness. |
| **1** | B (Sceptic) | Critique of all 14 gaps. 7 missing gaps found. Privacy violation flagged. | Harsh but accurate. Identified real blind spots. |
| **2** | A (Builder) | 21 gaps (14 + 7 new). All critiques addressed. Privacy fixed. Platform notes added. | Converged. Another loop would be bikeshedding. |

**Verdict:** Analysis is stable. Proceed to implementation.
