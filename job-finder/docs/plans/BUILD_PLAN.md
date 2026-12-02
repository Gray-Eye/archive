# Job-Finder — Build Plan

> Comprehensive build plan covering agent workflow, architectural decisions, implementation order, and task specifications. A new agent starting fresh should read this file + `Next_build.md` + `MDA-v2.md` to get full context.

---

## 1. Session History & Agent Workflow

### Phase 1: mda-analyst-v2 Deployment (2026-06-18)

**Trigger:** Priority 0 from original `Next_build.md`

**What happened:**
1. User had `mda-analyst-v2.md` prepared with formatting artifacts (stray preambles, broken code fences)
2. Cleaned formatting — removed preamble lines 1-3, fixed code/Code markers, properly fenced decision tree
3. Ran dual-agent adversarial loop:
   - **Agent A (Builder):** Analyzed project, consolidated v1's 48 gaps → 14 gaps. Optimized for shipping velocity. 4 new gaps found (Site Adapters, LLM Validation, CLI, Tests).
   - **Agent B (Sceptic):** Critiqued all 14 gaps. Found 7 missing cross-cutting gaps (M1-M7: Platform, Migration, Interruption, Cost, Offline, Dedup, Artifacts). Flagged **critical privacy violation** — Builder's smart default sent CV + job history to OpenAI.
   - **Agent A (Loop 2 refinement):** Integrated all critiques. 21 gaps (14 + 7 new). Privacy fixed (sentence-transformers local, OpenAI opt-in). Windows platform risks added. FAISS demoted, Playwright demoted, trafilatura dropped.
4. Convergence reached at Loop 2 — Loop 3 would be bikeshedding
5. Output: `docs/MDA-v2.md` (769 lines, 21 gaps with decision trees + 4 profiles + platform risk notes)

**Key files produced:**
- `.opencode/agents/mda-analyst-v2.md` — cleaned agent definition
- `docs/MDA-v2.md` — 21-gap v2 analysis
- `task-completed/2026-06-18_003-mda-v2-deploy.md` — task log

### Phase 2: User Guidance Integration (2026-06-18)

**Trigger:** User reviewed v2 analysis and provided guidance in `Next_build_priority.md`

**User's answers override v2 analysis in these ways:**

| v2 Conservative Default | User's Reality | Impact |
|------------------------|---------------|--------|
| Avoid FAISS (Windows build tools) | **Already has Ollama + FAISS + Gemma 4 running** | Semantic search with FAISS is go from day 1 |
| Privacy: sent to OpenAI with opt-in | **Never send CV/cover letter externally** | Zero external LLM. Local model + templates only |
| Smart Default profiles | Smart Default, Robust if big win with low complexity | Be pragmatic |
| Recommend sentence-transformers | Has Gemma 4 E2B, miniLM, Phi 4 available | Use existing models via Ollama |

**User's architectural decisions:**
1. Three-table schema: `raw_offers` → `offers` (cleaned + FeatEng) → `applied` (tracking)
2. Two-tier scoring: semantic search for discovery, TF-IDF for application keyword filling
3. Local model fills structured schema from unstructured job posts
4. Cover letters: templates filled by local model using word occurrence + semantic + personality

**Files produced:**
- `Next_build.md` — new task queue (P0-P6, M0-M11)
- `docs/plan/BUILD_PLAN.md` — this file

---

## 2. Architecture

### High-Level Pipeline

```
[Job Board] ──scrape──▶ [raw_offers] ──extract──▶ [offers] ──score──▶ [applied]
                            │                       │                   │
                            ▼                       ▼                   ▼
                     raw HTML + text         clean fields +        status + outcome
                                             embedding +           + CV/CL path
                                             features + score
```

### Three-Table Schema

```
raw_offers                          offers                              applied
┌────────────────────┐             ┌────────────────────┐             ┌────────────────────┐
│ id (PK)            │──┐         │ id (PK)            │──┐         │ id (PK)            │
│ source_url (UNIQUE)│  │         │ raw_id (FK)         │  │         │ offer_id (FK)      │
│ board              │  └────────▶│ title               │  └────────▶│ cv_variant         │
│ raw_html           │            │ company             │            │ cover_letter_path   │
│ raw_text           │            │ location            │            │ match_score         │
│ scraped_at         │            │ salary_min/max      │            │ tfidf_score         │
│ status             │            │ description_clean   │            │ applied_at          │
└────────────────────┘            │ skills (JSON)       │            │ status              │
                                  │ seniority           │            │ outcome             │
                                  │ embedding (BLOB)    │            └────────────────────┘
                                  │ features (JSON)     │
                                  │ score               │
                                  └────────────────────┘
```

### Data Flow

| Stage | From | To | Operation |
|-------|------|----|-----------|
| Scrape | Job board | `raw_offers` | HTTP request → HTML → text extraction |
| Extract | `raw_offers` | `offers` | LLM extraction → Pydantic validation → regex enrichment |
| Embed | `offers.description_clean` | `offers.embedding` + FAISS | Local model → numpy array → BLOB + FAISS index |
| Score | `offers` | `offers.score` | Semantic cosine + TF-IDF + structured match → composite |
| Apply | `offers` | `applied` | HITL report → user confirms → tracking record |

---

## 3. Technology Decisions (Locked)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Language** | Python 3.12+ | Cross-platform, existing ecosystem |
| **Database** | SQLite with WAL mode | Zero setup, file-based, single-user |
| **ORM/Migrations** | Alembic | Schema evolution, init-on-first-run |
| **Scraping (default)** | requests + BeautifulSoup | Lightest, fastest, 60% of boards static |
| **Scraping (opt-in)** | Playwright | For JS-heavy boards, per-board config |
| **Entity extraction** | Local LLM (Gemma 4 / miniLM / Phi 4) | via Ollama API. Pydantic validation on output |
| **Embeddings** | Local model via Ollama | Already running. Gemma 4 default, miniLM fallback |
| **Vector search** | FAISS | Already installed. Cache, rebuildable from SQLite |
| **TF-IDF** | scikit-learn TfidfVectorizer | Frozen corpus to prevent score drift |
| **Cover letters** | Templates + local model fill | Word occurrence + semantic + personality |
| **Dashboard** | Streamlit | Python-native, fast to prototype |
| **CLI framework** | typer | Windows-friendly, rich progress |
| **Testing** | pytest + VCR.py | Unit tests for pure functions, recorded fixtures for scraping |
| **Logging** | loguru | Structured, rotation, colorized console |
| **Privacy** | **Zero external data transmission** | No OpenAI key. No external LLM. All local |
| **Secrets** | .env + YAML (safe_load) | No RCE vector. Gitignored |

---

## 4. Task Specifications (for Agent Execution)

Each task below is self-contained. An agent assigned to a task should:
1. Read the task spec from this file + `Next_build.md`
2. Check `MDA-v2.md` for relevant gap analysis
3. Implement
4. Write test if applicable
5. Update `Next_build.md` status
6. Write task log to `task-completed/`

### M1: SQLite Schema (3 Tables)

**Files to create:**
- `src/db/__init__.py`
- `src/db/schema.py` — table definitions
- `src/db/connection.py` — connection manager
- `src/db/migrations/` — Alembic setup

**Implementation details:**
- Use SQLAlchemy Core ORM for table definitions
- WAL mode pragma on connection: `PRAGMA journal_mode=WAL`
- Per-offer transaction: each offer processed in `BEGIN...COMMIT` block
- `pathlib.Path` for DB path, stored in `pathlib.Path.home() / ".job-finder" / "job-finder.db"`
- Context manager `get_db() → Connection` for safe resource handling
- Alembic init: `alembic init src/db/migrations`
- First migration creates all 3 tables

**Schema constraints:**
- `raw_offers.source_url` UNIQUE (prevents duplicate scraping)
- `offers.raw_id` FK → `raw_offers.id` CASCADE DELETE
- `applied.offer_id` FK → `offers.id` CASCADE DELETE
- `offers.embedding` BLOB — store numpy array via `np_array.tobytes()` / `np.frombuffer()`
- `offers.skills` JSON — store via `json.dumps()` / `json.loads()`
- `offers.features` JSON — feature engineering output

**Verification:**
- `python -c "from src.db.connection import get_db; conn = get_db(); print(conn.execute('SELECT name FROM sqlite_master WHERE type='table'').fetchall())"` → shows 3 tables
- Alembic `alembic current` shows head migration applied

---

### M2: Config & Bootstrap CLI

**Files to create:**
- `src/config.py` — YAML config loader + settings model
- `src/cli/__init__.py` — typer app
- `src/cli/init.py` — `job-finder init` command
- `.env.template`

**Config YAML structure:**
```yaml
models:
  default: gemma4
  embedding: gemma4
  fallback: miniLM

faiss:
  index_path: ~/.job-finder/indices/offers.index

paths:
  output_dir: ~/.job-finder/output
  cv_dir: ~/.job-finder/cvs
  template_dir: ~/.job-finder/templates

scoring:
  weights:
    semantic: 0.4
    tfidf: 0.3
    structured: 0.3
  negative_filters:
    min_salary: null
    exclude_companies: []

boards:
  - name: example_board
    enabled: true
    base_url: https://example.com/jobs
    parser: requests  # or playwright
    delay_seconds: 3
```

**Init CLI behavior:**
- `job-finder init`:
  1. Create `~/.job-finder/` directory structure
  2. Write default `config.yaml` with above defaults
  3. Write `.env.template`
  4. Run `alembic upgrade head` (requires M1)
  5. Print "✓ Job-Finder initialized at ~/.job-finder/"

---

### M3: Local Model Integration

**Files to create:**
- `src/models/__init__.py`
- `src/models/base.py` — abstract model interface
- `src/models/embeddings.py` — embedding wrappers
- `src/models/extractor.py` — structured extraction

**Ollama wrapper:**
```python
class OllamaModel:
    def __init__(self, model_name: str, base_url: str = "http://localhost:11434"):
        self.model_name = model_name

    def generate(self, prompt: str, system: str = "", **kwargs) -> str:
        response = requests.post(f"{self.base_url}/api/generate", json={
            "model": self.model_name,
            "prompt": prompt,
            "system": system,
            "stream": False,
            **kwargs
        })
        return response.json()["response"]

    def embed(self, text: str | list[str]) -> list[float]:
        response = requests.post(f"{self.base_url}/api/embed", json={
            "model": self.model_name,
            "input": text
        })
        return response.json()["embeddings"]
```

**FAISS wrapper:**
```python
class FAISSIndex:
    def __init__(self, index_path: Path, dimension: int = 768):
        self.index_path = index_path
        if index_path.exists():
            self.index = faiss.read_index(str(index_path))
        else:
            self.index = faiss.IndexFlatL2(dimension)

    def add(self, embeddings: np.ndarray, ids: list[int]):
        self.index.add_with_ids(embeddings, np.array(ids))

    def search(self, query: np.ndarray, k: int = 20):
        distances, indices = self.index.search(query, k)
        return list(zip(indices[0], distances[0]))
```

**Verification:** `python -m src.models.base --verify` — confirms Ollama reachable, FAISS index loadable, miniLM importable.

---

### M4: Ingestion Pipeline

**Files to create:**
- `src/find_offer.py` — main scraper entry point
- `src/boards/__init__.py` — board registry
- `src/boards/base.py` — abstract board adapter
- `src/boards/example.py` — first concrete board

**Scraper contract (per board):**
```python
class JobBoardAdapter(ABC):
    @abstractmethod
    def search(self, query: str, max_pages: int = 5) -> list[dict]:
        """Return list of {url, raw_html, raw_text}"""
        ...

    @abstractmethod
    def parse_offer(self, url: str) -> dict | None:
        """Fetch single offer URL, return raw data"""
        ...
```

**requests+BS4 implementation:**
- HTTP GET with rotating user-agent
- Parse HTML with BeautifulSoup
- Extract main content via readability-lxml
- Store URL + raw_text in raw_offers

**Pagination:**
- URL param increment first (?page=2, ?start=25)
- Playwright click-based as fallback

---

### M5: Semantic Search Index

**Files to create:**
- `src/search.py`

**Flow:**
1. Load un-embedded offers from `raw_offers` WHERE `status='extracted'`
2. Generate embeddings via Ollama/miniLM
3. Store embedding BLOB in `offers.embedding`
4. Add to FAISS index
5. Save FAISS index to disk

**Search function:**
```python
def search_offers(query: str, k: int = 20) -> list[dict]:
    query_embedding = embed(query)
    results = faiss_index.search(query_embedding, k)
    # Fetch offers from DB by IDs
    return offers
```

---

### M6: Structured Extraction

**Files to create:**
- `src/processing.py` — main processing pipeline
- `src/extractors/__init__.py`
- `src/extractors/salary.py` — salary normalization
- `src/extractors/location.py` — location parsing
- `src/models/extractor.py` — LLM extraction wrapper

**LLM extraction prompt:**
```
You are a job posting parser. Extract structured data from the following job description.
Return ONLY valid JSON with these fields:
- title (string)
- company (string)
- location (string)
- salary_min (number or null)
- salary_max (number or null)
- currency (string, default "EUR")
- required_skills (list of strings)
- preferred_skills (list of strings)
- seniority (string: "entry", "mid", "senior", "lead", "executive" or null)
- employment_type (string: "full-time", "part-time", "contract", "internship" or null)

Job description:
{raw_text}
```

**Validation:** Pydantic model matching the schema. Retry with temperature=0 if first attempt fails JSON parsing. On second failure, flag for manual review (status='failed').

---

### M7: Scoring

**Files to create:**
- `src/classify_score.py` — main scorer
- `src/scoring/__init__.py`
- `src/scoring/semantic.py` — cosine similarity
- `src/scoring/tfidf.py` — TF-IDF scorer
- `src/scoring/composite.py` — weighted blend

**TF-IDF corpus:** Fit on cleaned descriptions. Freeze IDF vectors after initial fit. Store in `~/.job-finder/corpus/tfidf.pkl`. Offer descriptions that don't overlap with profile tokens get score 0.

**Composite formula:**
```
score = semantic_cosine * 0.4 + tfidf_keyword_density * 0.3 + structured_match * 0.3
```

**Negative filters applied before scoring:**
- salary_min < user_min_salary → skip
- company in exclude_list → skip
- seniority below threshold → skip

---

### M8: Application Templates

**Files to create:**
- `src/prepare_application.py` — main application prep
- `templates/` — cover letter templates

**Template format (Jinja2 or simple string templates):**
```
Dear {company} Hiring Team,

I am writing to express my interest in the {role} position. With my background in {skills_highlight}, I am confident I can contribute to {company}'s success.

{experience_relevant}

I look forward to discussing how my skills align with your team's needs.

Best regards,
[User Name]
```

**Local model fill:**
1. Extract top-10 keywords from job post that match user's CV
2. Map each keyword to a specific experience bullet from the CV
3. Model rewrites the keyword + experience into natural prose
4. Fill template placeholder

**Output:** `output/{date}-{board}/{offer_id}_cover_letter.md`

---

### M9: HITL Apply Report

**Files to create:**
- `src/apply.py`

**Report HTML:**
```html
<h1>Applications Ready — 2026-06-18</h1>
<table>
  <tr><th>Score</th><th>Company</th><th>Role</th><th>CV</th><th>Cover Letter</th><th>Action</th></tr>
  <tr class="high"><td>92%</td><td>Acme Corp</td><td>Senior Python Dev</td><td>cv-swe.pdf</td><td>preview</td><td>Apply</td></tr>
  <tr class="medium"><td>72%</td><td>Beta Inc</td><td>Full Stack Dev</td><td>cv-swe.pdf</td><td>preview</td><td>Review</td></tr>
  <tr class="low"><td>45%</td><td>Gamma LLC</td><td>Junior Dev</td><td>—</td><td>—</td><td>Archived</td></tr>
</table>
```

---

### M10: Monitor & Dashboard

**Files to create:**
- `src/monitor_viz.py` — CLI metrics
- `src/dashboard.py` — Streamlit dashboard

**CLI:** `python -m src.monitor_viz` — prints pipeline funnel + KPI table

**Streamlit:** `streamlit run src/dashboard.py` — interactive dashboard

**KPIs:**
- Total offers scraped
- Offers cleaned (% success)
- Average score
- Top 5 boards by volume
- Applied count
- Score distribution histogram

---

### M11: Hardening

**Error handling:** tenacity retry decorator on all network calls (scrape, Ollama, embeddings). Exponential backoff, max 3 retries.

**Logging:** loguru. Format: `{time} | {level} | {module}:{line} | {message}`. Rotate at 10MB. Keep 5 rotations.

**Dedup:** `rapidfuzz.fuzz.ratio(title + company) > 85` = duplicate. Cross-board dedup.

**Interruption:** `SIGINT` handler flushes checkpoint, logs current state. `--resume` flag reads checkpoint, skips completed offers.

---

## 5. Dependency Map

```
M1 (Schema) ──────────────────────────────────────────────────────────────────────────┐
                                                                                       │
M2 (Config) ──────┬───────────────────────────────────────────────────────────────────┤
                   │                                                                   │
M3 (Models) ───────┼──────────────┬───────────────────────────────────────────────────┤
                   │              │                                                   │
M4 (Scrape) ───────┼──────────────┼──────────┬────────────────────────────────────────┤
                   │              │          │                                        │
M5 (Search) ───────┼──────────────┼──────────┼──────────┬─────────────────────────────┤
                   │              │          │          │                             │
M6 (Extract) ──────┼──────────────┼──────────┼──────────┼──────────┬──────────────────┤
                   │              │          │          │          │                  │
M7 (Score) ────────┼──────────────┼──────────┼──────────┼──────────┼──────────┬───────┤
                   │              │          │          │          │          │       │
M8 (Templates) ────┼──────────────┼──────────┼──────────┼──────────┼──────────┼───┬───┤
                   │              │          │          │          │          │   │   │
M9 (Apply) ────────┼──────────────┼──────────┼──────────┼──────────┼──────────┼───┼───┤
                   │              │          │          │          │          │   │   │
M10 (Dashboard) ───┼──────────────┼──────────┼──────────┼──────────┼──────────┼───┼───┤
                   │              │          │          │          │          │   │   │
M11 (Hardening) ───┼──────────────┼──────────┼──────────┼──────────┼──────────┼───┼───┤
                   ▼              ▼          ▼          ▼          ▼          ▼   ▼   ▼
              Implementation Order: M1 → M2 → M3 → M4 → M5 → M6 → M7 → M8 → M9 → M10
                                                                                     M11 (anytime after M7)
```

---

## 6. Key Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Ollama crash mid-pipeline | Medium | High — pipeline stops | Tenacity retries, circuit breaker, log + skip |
| FAISS index corruption | Low | High — silent wrong matches | Rebuildable from SQLite. Integrity check on load |
| Prompt fragility (extraction) | Medium | Medium — bad data in offers | Pydantic validation + retry + manual review queue |
| Job board HTML changes | High | Medium — scraper breaks | Per-board adapter pattern. Quick fix per board |
| WSL2 memory pressure | Medium | Medium — Ollama slowdown | `.wslconfig` memory cap. miniLM fallback |
| SQLite concurrency issues | Low | Medium — database is locked | WAL mode + timeout=5 + per-offer transactions |
| Missing TF-IDF corpus at startup | High (first run) | Low — no scores | Fallback to BM25/raw keyword overlap |
| Streamlit dies on terminal close | Medium | Low — dashboard lost | Document keeping terminal open. VS Code integrated terminal |

---

## 7. File Map

```
job-finder/
├── .opencode/agents/
│   ├── mda-analyst.md         # v1 agent
│   └── mda-analyst-v2.md      # v2 agent (dual-loop)
├── docs/
│   ├── MDA.md                 # v1 gap analysis (41 gaps)
│   ├── MDA-v2.md              # v2 gap analysis (21 gaps)
│   └── plan/
│       └── BUILD_PLAN.md      # This file
├── src/
│   ├── __init__.py
│   ├── config.py              # YAML config loader [M2]
│   ├── search.py              # Semantic search [M5]
│   ├── find_offer.py          # Scraper [M4]
│   ├── processing.py          # Structured extraction [M6]
│   ├── classify_score.py      # Scoring [M7]
│   ├── prepare_application.py # Templates + fill [M8]
│   ├── apply.py               # HITL report [M9]
│   ├── monitor_viz.py         # CLI metrics [M10]
│   ├── dashboard.py           # Streamlit [M10]
│   ├── db/
│   │   ├── __init__.py
│   │   ├── schema.py          # Table definitions [M1]
│   │   ├── connection.py      # Connection manager [M1]
│   │   └── migrations/        # Alembic [M1]
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py            # Model interface [M3]
│   │   ├── embeddings.py      # Ollama/miniLM wrappers [M3]
│   │   └── extractor.py       # LLM extraction wrapper [M3, M6]
│   ├── boards/
│   │   ├── __init__.py
│   │   ├── base.py            # Board adapter ABC [M4]
│   │   └── example.py         # First concrete board [M4]
│   ├── extractors/
│   │   ├── __init__.py
│   │   ├── salary.py          # Salary normalization [M6]
│   │   └── location.py        # Location parsing [M6]
│   ├── scoring/
│   │   ├── __init__.py
│   │   ├── semantic.py        # Cosine similarity [M7]
│   │   ├── tfidf.py           # TF-IDF scorer [M7]
│   │   └── composite.py       # Weighted blend [M7]
│   └── cli/
│       ├── __init__.py        # typer app [M2]
│       └── init.py            # init command [M2]
├── templates/
│   └── cover_letter.md        # Cover letter template [M8]
├── tests/
│   └── ...                    # Test files (per task)
├── Next_build.md              # Task queue
├── AGENTS.md                  # Project identity
├── opencode.jsonc             # Agent config
└── requirements.txt
```

---

## 8. Agent Handoff Instructions

A new agent inheriting this session should:

1. **Read these files in order:**
   - `AGENTS.md` — project identity and rules
   - `Next_build.md` — current task queue (starts at M1)
   - `docs/MDA-v2.md` — gap analysis reference
   - `docs/plan/BUILD_PLAN.md` — build plan (this file)
   - `task-completed/2026-06-18_003-mda-v2-deploy.md` — last completed task

2. **Start with M1** — implement the three-table SQLite schema. Follow the spec in §4 M1 above.

3. **For each task:**
   - Implement the code
   - Add unit tests (pytest) for pure functions
   - Update `Next_build.md` status
   - Write task log to `task-completed/YYYY-MM-DD_NNN-title.md`

4. **Remember:**
   - User already has Ollama + FAISS + Gemma 4 — don't recommend alternatives
   - **Never send CV/cover letter externally** — this is a hard rule
   - Smart Default is preferred, Robust is OK if significant win with low complexity
   - Use `pathlib.Path` everywhere — never hardcode `\` or `/`
   - All models run locally via Ollama
   - Cover letters use templates filled by local model (word occurrence + semantic + personality)
