# Job-Finder — Must Define Areas (MDA)

> A gap analysis at the junction of business knowledge and AI agent operational requirements.
> Each gap represents an architectural, technical, business, operational, security, or agent-operational decision point that must be resolved before or during implementation.

**Total gaps identified: 41**
**Last updated:** 2026-06-16

---

## Tier 1: Foundational — Architecture & Data

These decisions shape the entire project. Hard to reverse once implementation begins.

---

### Gap 1: Data Layer — Database Engine

**Question:** What database should store scraped offers, CV metadata, application state, and analytics?

| Option | For | Against |
|--------|-----|---------|
| **SQLite only** | Zero setup, no server, file-based, good for single-user. Full-text search via FTS5. Battle-tested for desktop tools. | No concurrent writes. No native vector/embedding support. Hard to scale if >100K offers. |
| **SQLite + ChromaDB** | Keeps SQLite simplicity for structured data. Chroma adds vector search for semantic matching. Both embeddable — no server. | Two data stores to manage. Chroma adds ~200MB dependency. Data consistency between stores is manual. |
| **PostgreSQL + pgvector** | Single DB for relational + vector search. Concurrent access. Battle-tested. Rich SQL features (window functions, CTEs). | Heavy setup (Docker or install). Overkill for single-user. Adds ops overhead. Local install on Windows is non-trivial. |
| **SQLite + FAISS index file** | FAISS is pure vector index — no server, fast. File-based, easy to backup. | No built-in persistence layer (you implement save/load). No metadata filtering in FAISS (must use separate SQL). |

**Impact:** Affects Gap 2 (schema), Gap 8 (embeddings), Gap 6 (scoring), Gap 30 (backup).

---

### Gap 2: Database Schema Design

**Question:** How should the database tables be structured?

| Option | For | Against |
|--------|-----|---------|
| **Single offers table** | Simple, fast to develop. All fields in one place. Easy to query. | No separation of concerns. Hard to extend. Wastes space on NULL-heavy rows. |
| **Normalized multi-table** | `offers` + `companies` + `locations` + `skills` + `applications`. Clean data, no duplication. Easy to query per entity. | JOINs everywhere. More complex migrations. Overkill if only 1 company per offer. |
| **Offers + applications + events** | Offers store raw/parsed data. Applications track status. Events log timeline. Covers the full pipeline. | Three tables minimum. Events table grows fast. |
| **Single table + JSON columns** | Flexible schema (store unknown fields in JSON). Fast to prototype. SQLite supports JSON well. | Can't index JSON fields cleanly. Harder to validate at DB level. Not relational. |

**Recommendation for solo dev:** Start with single table + JSON, migrate to multi-table if complexity demands it.

---

### Gap 3: Python Version & Environment Management

**Question:** What Python version and dependency management strategy?

| Option | For | Against |
|--------|-----|---------|
| **Python 3.12+ with venv** | Built-in, zero extra tools. Standard across teams. Works everywhere. | Manual dependency management. No lockfile by default. Reproducibility requires pip freeze. |
| **Python + uv** | 10-100x faster pip. Lockfile support. Single binary install. Works as venv replacement. | Newer tool (2024). Smaller community. Some edge cases with native packages. |
| **Python + Poetry** | Full dependency resolution. Lockfile. Build system. Growing ecosystem. | Extra install step. Can be slow on large dep trees. Some dependency hell in complex projects. |
| **Python + Conda** | Best for mixed Python/C dependencies. Great for ML/data science. Environment + package in one. | Heavy (Miniconda ~500MB). Slower solves. Not pip-compatible for all packages. |

---

### Gap 4: Configuration Management

**Question:** How should settings, credentials, and site-specific config be managed?

| Option | For | Against |
|--------|-----|---------|
| **.env file** | Universal standard. Works with python-dotenv. Gitignored by convention. Simple. | Flat key-value only. No nesting or structure. Easy to create messy configs. |
| **YAML config file** | Hierarchical. Readable. Site-specific config blocks. Supports comments. | Not for secrets (should be gitignored env vars). Needs YAML parser. |
| **TOML config file** | Python's stdlib tomllib (3.11+). Clean syntax. Designed for config. | Less ecosystem support than YAML. Not as human-readable as YAML for complex nested data. |
| **Python config module** | Full power of Python. Dynamic config computation. Importable. | Can't be read by non-Python tools. Easy to accidentally commit secrets. Less standard. |

**Recommendation:** Use `.env` for secrets + YAML/TOML for structured config (sites, weights, thresholds).

---

### Gap 5: State Management Across Pipeline Stages

**Question:** How do modules communicate state between pipeline stages (find → process → score → apply)?

| Option | For | Against |
|--------|-----|---------|
| **Database as message bus** | Each stage reads/writes DB. Decoupled. Restartable from any stage. SQLite is always available. | DB calls for every step. Need status fields. No event-driven flow. |
| **In-memory pipeline (function calls)** | Fast. No serialization. Simple. Easy to debug. | Can't restart mid-pipeline. Uses RAM. All stages coupled in one process. |
| **File-based stage outputs (JSON/Parquet)** | Inspectable. Debuggable. Can parallelize stages. | I/O overhead. File management. Schema must match between stages. |
| **Queue (Redis / in-process)** | Decoupled. Async possible. Can add workers. | Redis adds server dependency. Overkill for single-user linear pipeline. |

---

## Tier 2: Core Logic — Scraping & Processing

These decisions affect how job data enters the system and how it is understood.

---

### Gap 6: Scraping Stack

**Question:** What technology drives the web scraping pipeline?

| Option | For | Against |
|--------|-----|---------|
| **Requests + BeautifulSoup** | Lightweight. Battle-tested. Fastest for static HTML. No browser overhead. Simple to debug. | Can't render JavaScript. Breaks on SPAs (many job boards are React). No human-like interaction. |
| **Playwright** | Modern, fast browser automation. Auto-wait API. Stealth mode available. Cross-browser. | Heavier dependency (~200MB browser binary). Slower than HTTP-only. Overkill for simple pages. |
| **Selenium** | Most established. Widest browser support. Largest community. | Slower than Playwright. More boilerplate. Heavier resource usage. API less modern. |
| **Playwright + requests hybrid** | Use requests for simple pages, Playwright fallback for JS-heavy. Best performance. | Two code paths to maintain. Need logic to detect when to switch. |

---

### Gap 7: Text Extraction From Job Pages

**Question:** How to extract clean job description text from scraped HTML?

| Option | For | Against |
|--------|-----|---------|
| **BeautifulSoup selectors** | Full control. You know exactly what's extracted. CSS selector based. | Fragile — breaks when site HTML changes. Per-site selector maintenance. |
| **Trafilatura** | Designed for article/text extraction. Handles boilerplate removal. High recall. | May miss structured data (salary table, skills list). Less flexible for customization. |
| **Readability algorithm (python-readability)** | Extracts main content. Handles varied layouts. Lightweight. | Same limitations as Trafilatura for structured data. |
| **LLM-based extraction** | Adapts to any layout. Understands context. Can extract structured fields from unstructured text. | Slow (per-job LLM call). Expensive at scale (API costs). Unpredictable output without careful prompting. |
| **Hybrid: selector for known sites + LLM fallback** | Fast for known sites. Robust for unknown. | Two systems to maintain. Need site detection logic. |

---

### Gap 8: Entity Extraction — Skills, Location, Experience, Salary

**Question:** How to parse structured fields from unstructured job descriptions?

| Option | For | Against |
|--------|-----|---------|
| **Regex + keyword lists** | Fast. Predictable. No dependencies. Easy to debug. | Maintenance burden. Incomplete — misses variants. Can't handle "senior software engineer" vs "Sr SWE". |
| **spaCy NER + custom patterns** | Standard NLP. Handles variants. Extensible with custom entities. | Needs model download (~50MB+). Requires labeled data for custom entities. Overkill for simple extraction. |
| **skillNer (skill extraction library)** | Purpose-built for skill extraction. Pre-trained on O*NET taxonomy. | Only extracts skills, not location/salary/experience. O*NET taxonomy focused on US. |
| **LLM structured extraction** | Best accuracy. Handles any field. Adapts to context and format. Single approach for all fields. | Cost (tokens per job). Latency. Needs careful prompting for consistent JSON output. |
| **Regex pre-filter + LLM refinement** | Fast for common patterns. LLM only for edge cases. Cost-efficient. | Two extraction paths. Logic to decide when to use which. |

---

### Gap 9: Salary Parsing & Normalization

**Question:** How to extract, normalize, and compare salary information across varied formats?

| Option | For | Against |
|--------|-----|---------|
| **Regex patterns only** | Fast. Predictable. Handles common formats ($50K, 50k-80k, £40,000). Zero dependencies. | Misses uncommon formats. Breaks on "competitive", "DOE", or ranges in text. No currency conversion built-in. |
| **Normalization library (salary-parser, coinpa)** | Handles many formats. Some support currency conversion. | Limited ecosystem (few maintained libraries). May not handle all edge cases. |
| **LLM-based extraction** | Handles any format. Understands context ("up to £60K depending on experience"). Can normalize to single currency. | Slow. Cost per job. Needs validation step (LLM may hallucinate numbers). |
| **Hybrid: regex majority + LLM edge cases** | Regex handles 80%+ of cases. LLM only for unclear formats. Efficient. | Two paths. Need to detect when regex was insufficient. |

---

### Gap 10: Language Detection & Handling

**Question:** Should the system handle job offers in multiple languages?

| Option | For | Against |
|--------|-----|---------|
| **English only** | Simplest. Single NLP pipeline. No translation needed. | Misses non-English job boards. Can't search local markets. |
| **Detect + process in original language** | Covers all sources. No translation quality loss. NLP fails gracefully. | Needs multilingual NLP. Scoring across languages is inconsistent. |
| **Detect + translate to English** | Single-language pipeline after translation. Covers all sources. | Translation quality varies. Extra API cost (or local model). Latency added per job. |

---

## Tier 3: Scoring & Matching

These decisions determine how offers are ranked, filtered, and matched to the user's profile.

---

### Gap 11: Scoring Algorithm

**Question:** How should each job offer be scored against the user's profile?

| Option | For | Against |
|--------|-----|---------|
| **Keyword overlap** | Simple. Fast. Transparent — you know exactly why something scored. Zero ML dependencies. | Misses synonyms. No semantic understanding. "Software engineer" ≠ "SWE" ≠ "developer" without manual mapping. |
| **TF-IDF + cosine similarity** | Better than keyword. Standard NLP technique. Lightweight. Works without labeled data. | Still term-based. Misses context. Doesn't understand "React" is related to "frontend". |
| **Embedding cosine similarity** | Semantic understanding. Catches synonyms and related concepts. Single vector comparison. | Needs embedding model (see Gap 12). Harder to debug ("why did this score 0.85?"). |
| **Hybrid: weighted composite** | Skills match + location fit + salary fit + experience level. Best accuracy. Customizable weights (see Gap 14). | Most complex to implement and tune. Many moving parts. |

---

### Gap 12: Embedding Model for Semantic Search

**Question:** If using embeddings for matching, which model?

| Option | For | Against |
|--------|-----|---------|
| **all-MiniLM-L6-v2** | Small (~80MB). Fast inference. Sentence-Transformers compatible. Good enough for semantic similarity. | Limited multilingual support. 384-dim vectors (lower precision than larger models). |
| **BGE-small-en-v1.5** | Better retrieval quality than MiniLM. Purpose-built for RAG/semantic search. | ~100MB. English only. Slower than MiniLM. |
| **BGE-m3** | Multilingual. Supports dense + sparse + multi-vec. Best quality for retrieval. | ~2GB model. GPU recommended. Heavy for a scraper tool. |
| **OpenAI embeddings API** | Best quality. Multilingual. No local storage. Always updated. | Cost ($0.10-0.20/1M tokens). Requires internet. Privacy — sends text to OpenAI. |
| **Ollama embedding models (nomic-embed-text, etc.)** | Local, no data leaves machine. Decent quality. Simple API (Ollama). | Needs Ollama running. Slower than sentence-transformers. Adds dependency. |

---

### Gap 13: Profile Representation

**Question:** How is the user's professional profile represented for matching?

| Option | For | Against |
|--------|-----|---------|
| **Structured fields (skills list, years exp, location, salary target)** | Explicit. Easy to reason about. Directly mappable to DB fields. | Can't capture nuance. No "soft skills" or career narrative. Updating requires manual edits. |
| **Free-text profile + embedding** | Captures full context. Semantic matching works naturally. Rich representation. | Harder to extract specific fields for filtering. Embedding changes if profile is edited (re-index needed). |
| **Hybrid: structured + free-text embedding** | Best of both. Filter by structured fields, score by semantic match. | Two representations to maintain and sync. Most complex. |
| **CV document(s) as profile** | Already exists — no separate profile creation needed. Reflects real experience. | Unstructured. Hard to query specific skills. Multiple CVs mean multiple vectors. |

---

### Gap 14: Weight System for Scoring Dimensions

**Question:** How should different matching dimensions be weighted in the composite score?

| Option | For | Against |
|--------|-----|---------|
| **Equal weights** | Simple. Transparent. No tuning needed. | Doesn't reflect real priorities. Skills match more important than location? |
| **Fixed weights (e.g., Skills=50%, Location=25%, Salary=15%, Seniority=10%)** | Predictable. Tunable. Easy to explain. | Same weights for all jobs. A remote job shouldn't weigh location heavily. |
| **Job-type-dependent weights** | Adaptive — remote jobs lower location weight. Contract jobs weigh salary higher. | Complex to define weight matrices. Needs job classification first (see Gap 15). |
| **User-configurable weights** | User controls their priorities. Transparent. | Adds UI overhead. Users may not know optimal weights. Needs a config interface. |

---

### Gap 15: Job Classification / Categorization

**Question:** How should job offers be classified into categories (role type, industry, seniority)?

| Option | For | Against |
|--------|-----|---------|
| **Keyword-based rules** | Simple. Fast. Transparent. | Rigid. Misses nuanced categories. Maintenance heavy. |
| **LLM-based classification** | Highly accurate. Adaptable to any schema. Can explain reasoning. | Cost per job. Latency. Needs consistent output format. |
| **Zero-shot classification (HF models)** | No training needed. Reasonable accuracy. Local inference. | Model size varies. Less accurate than LLM. Limited label space. |
| **Pre-defined categories only** | Simple. Predictable. Easy to filter on. | May not cover all job types. Misses niche roles. |

---

### Gap 16: Negative Filter / Rejection Strategy

**Question:** How should clearly unsuitable offers be filtered out?

| Option | For | Against |
|--------|-----|---------|
| **Keyword blacklist** | Simple. Predictable. Fast. Terms like "intern", "unpaid", "commission-only". | Rigid. "Senior intern" would be wrongly rejected. Maintenance overhead. |
| **LLM-based rejection** | Understands context. Can reject based on nuanced criteria. Adaptable. | Cost. Slower. May over-reject if overly cautious. Harder to debug. |
| **Score floor + human review for borderline** | Simple filter + human judgment for edge cases. Best accuracy. | Requires user time for review. Borderline cases still need decisions. |
| **Hybrid: keyword pre-filter + LLM refinement** | Fast rejection of obvious mismatches. LLM for contextual rejection. | Two systems. Need rules for which takes precedence. |

---

## Tier 4: AI & LLM Integration

These decisions govern how language models are used throughout the pipeline.

---

### Gap 17: LLM Provider

**Question:** Which LLM provider should power cover letter generation and analysis tasks?

| Option | For | Against |
|--------|-----|---------|
| **Ollama (local models)** | Free. Private — no data leaves machine. Works offline. No API keys needed. | Weaker models (Gemma, Phi, Llama). Slower on CPU. Needs 8GB+ RAM for decent models. |
| **OpenAI API (GPT-4o mini / GPT-4o)** | Best-in-class models. Fast. Cheap (GPT-4o mini: ~$0.15/1M input). Reliable API. | Costs money. Requires internet. Privacy — prompts sent to OpenAI. Vendor lock-in. |
| **Anthropic API (Claude Haiku / Sonnet)** | Excellent for structured output (JSON mode). Long context window (200K). Safety-focused. | Costs more than OpenAI for high volume. Needs internet. Newer API — smaller ecosystem. |
| **Hybrid: Ollama for drafts, API for final** | Free for most work. Best quality for important outputs. | Two code paths. API key still needed. Complexity of fallback logic. |
| **OpenRouter** | Single API for all providers. Pay-as-you-go. Easy to switch models. | Adds third-party dependency. Margin on top of provider costs. API reliability varies. |

---

### Gap 18: Embedding Service

**Question:** Where do embeddings for semantic search and matching come from?

| Option | For | Against |
|--------|-----|---------|
| **Sentence-Transformers (local)** | Free. Fast on GPU. No internet needed. Full control. | Model download (80MB-2GB). CPU inference can be slow for batch processing. |
| **Ollama embeddings** | Simple API (curl/Python). Works with any Ollama model. No Python ML libs needed. | Needs Ollama running. Slower than Sentence-Transformers. Less control over inference params. |
| **OpenAI embeddings API** | Best quality. Text-embedding-3-small is cheap ($0.02/1M). 1536-dim vectors. | Cost at scale. Privacy. Internet required. Vendor lock-in. |
| **FastEmbed (Qdrant)** | Fast, lightweight, no GPU needed. Good retrieval quality. Quantized models. | Smaller model selection. Newer library. Smaller community. |

---

### Gap 19: Prompt Management System

**Question:** How to manage, version, and iterate on LLM prompts?

| Option | For | Against |
|--------|-----|---------|
| **Hardcoded strings in Python** | Simplest. No extra files. Fast iteration. Good for small number of prompts. | Can't version separately. Changes require code deploy. Harder to review. |
| **Jinja2 template files** | Separation of concerns. Easy to edit prompts without touching code. Versionable. | Extra dependency. File organization overhead. Template inheritance adds complexity. |
| **YAML prompt library with metadata** | Organized. Each prompt has name, version, model, expected format. Self-documenting. | Custom system to build and maintain. No standard tooling. |
| **LangChain prompt templates** | Full framework. Hub integration. Versioning support. | Heavy dependency. LangChain API churn (breaking changes). Overkill for simple prompting. |

---

### Gap 20: LLM Cost Tracking

**Question:** How to track and manage LLM API costs (if using paid providers)?

| Option | For | Against |
|--------|-----|---------|
| **Ignore (free tier/local only)** | Simple. Free. No tracking needed. | Can't use paid models. Limited to on-prem capabilities. |
| **Manual calculation** | Awareness of costs. Zero dependencies. | Easy to forget. Approximate at best. |
| **OpenAI usage dashboard** | Accurate. Built-in. Granular per API key. | OpenAI only. Doesn't cover multi-provider. |
| **Log each call with token count** | Full audit trail. Can analyze cost per job, per stage. | Implementation effort. Storage for logs. Privacy — logs contain prompt data. |

---

### Gap 21: LLM Fallback Strategy

**Question:** What happens when the LLM is unavailable (API down, Ollama crash, rate limited)?

| Option | For | Against |
|--------|-----|---------|
| **Fail fast** | Simple. Clear error states. No silent failures. | Pipeline stops entirely. Frustrating when transient. |
| **Queue and retry** | Resilient. Jobs eventually processed. | Requires queue infrastructure. Delayed processing. |
| **Fallback to simpler method** | Graceful degradation. Regex covers 60% of what LLM does. Better than nothing. | Two code paths for every LLM feature. Maintenance. Quality drop is noticeable. |
| **Cache LLM results** | Repeated prompts return instantly. Zero cost. | Cache invalidation is hard. Jobs with similar but not identical text may need different outputs. |

---

## Tier 5: Pipeline & Automation

These decisions affect how the system operates over time — scheduling, resilience, and maintenance.

---

### Gap 22: Scheduling Strategy

**Question:** How and when should the pipeline run?

| Option | For | Against |
|--------|-----|---------|
| **Manual run** | Full control. Simple. No infrastructure. | Requires user initiation. Job postings may expire before you run it. |
| **Windows Task Scheduler** | OS-native. Reliable. Free. Runs even when not logged in (with config). | Windows-specific. Not portable. Debugging failures is harder. |
| **Cron (via WSL or Git Bash)** | Standard, predictable. Runs on schedule. | Requires WSL setup on Windows. Not all Windows users have WSL. |
| **APScheduler (in-process)** | Python-native. Flexible scheduling. Runs as part of the app. | Needs the Python process to be running. Can't survive reboot. |
| **GitHub Actions scheduled workflow** | Free. Cloud-hosted. Good for asynchronous pipelines. Logs built-in. | Needs internet. Repo must be public or paid plan. Secrets management through GitHub. |

---

### Gap 23: Error Handling & Resilience

**Question:** How should the system handle failures at each pipeline stage?

| Option | For | Against |
|--------|-----|---------|
| **Try/except with logging** | Simple. Built-in. Good enough for a solo tool. | No automatic recovery. Failures require manual re-run. |
| **Tenacity (retry decorator)** | Configurable retries. Exponential backoff. Easy to add to any function. | Extra dependency. Can mask permanent failures if not configured carefully. |
| **Circuit breaker pattern** | Protects external services from repeated calls. Graceful degradation. | Overkill for solo tool. Adds complexity. Python circuit-breaker libs are immature. |
| **Stage-level restart (save progress per stage)** | Resume from failure point. No re-scraping needed. | Must persist intermediate state. Logic to detect and skip completed stages. |

---

### Gap 24: Logging Framework

**Question:** How should the system log events, errors, and pipeline progress?

| Option | For | Against |
|--------|-----|---------|
| **print statements** | Zero setup. Fast. Good enough for a script. | No log levels. No filtering. No file output. Lost in terminal history. |
| **logging (stdlib)** | Built-in. Log levels. File + console handlers. Format control. | Verbose configuration. Less ergonomic API. |
| **loguru** | Elegant API. Easy rotation. Colorized console. Zero boilerplate. | Extra dependency. Less standard for production systems. |
| **structlog** | Structured (JSON) logs. Machine-parseable. Good for analytics on log data. | Overhead for a scraper tool. More complex setup. |

---

### Gap 25: Anti-Blocking Strategy

**Question:** How to avoid being blocked by job boards?

| Option | For | Against |
|--------|-----|---------|
| **Random delays + polite behavior** | Simple. Good enough for small-scale scraping. Respectful. | Won't protect against aggressive blocking. Too slow at scale. |
| **Playwright stealth (playwright-stealth)** | Mimics real browser fingerprint. Harder to detect. No extra infra. | Stealth scripts can be detected and patched by sites. Adds ~20% overhead per page load. |
| **Rotating user agents + viewport** | Low effort. Basic anti-detection. Free. | Minimal protection. Sites check beyond UA (WebGL, fonts, canvas fingerprinting). |
| **Proxy rotation (residential/mobile proxies)** | Best protection. Different IP per request. Hard to block. | Costs money ($2-10/GB). Setup complexity. Slower. |
| **Avoid aggressive automation on sensitive sites** | Simplest. Use official APIs or manual search for sites that block. | Limits data sources. Manual search for key sites defeats automation. |

---

### Gap 26: Rate Limiting & Politeness

**Question:** What rate limits should the scraper observe?

| Option | For | Against |
|--------|-----|---------|
| **Fixed 5-second delay** | Simple. Respectful. Easy to implement. | Too slow for large job boards (100s of listings). Too fast for some sensitive sites. |
| **Per-domain configurable delays** | Respectful to each site's tolerance. Can be faster on robust sites. | Configuration overhead. Need to tune per domain. |
| **Adaptive rate limiting** | Starts fast, slows on 429/403. Learns optimal speed. | Complex to implement. May still hit rate limits before backing off. |
| **Respect robots.txt + crawl-delay** | Gold standard for polite scraping. Legal best practice. | Some sites have no crawl-delay. Some set unreasonably long delays. |

---

### Gap 27: Pagination & Navigation Strategy

**Question:** How to navigate through multiple pages of job listings?

| Option | For | Against |
|--------|-----|---------|
| **URL-based pagination (?page=2)** | Simple. Fast. No browser needed. Reliable. | Many modern job boards use JS pagination (infinite scroll, lazy load). |
| **Playwright click-based** | Handles any pagination UI. Click "Next", detect "Load more". Works everywhere. | Slower. Fragile — UI changes break selectors. |
| **Infinite scroll automation** | Catches modern single-page listings. | Hard to detect when all content is loaded. Can enter infinite loop if implemented wrong. |
| **API reverse-engineering** | Fastest (direct JSON). Reliable. No scraping needed. | Fragile — API endpoints change. Against ToS of some sites. No consent given. |

---

### Gap 28: Job Board Source Management

**Question:** How to manage which job boards are scraped and their configurations?

| Option | For | Against |
|--------|-----|---------|
| **Hardcoded in code** | Simple. Fast to develop. | Adding/modifying sources requires code changes. Can't add without deploy. |
| **YAML config file** | Easy to add new sources. No code changes. Can have search URLs, selectors, delays per source. | Must design a selector config format. Different sites have different HTML structures — config can get complex. |
| **DB-stored sources** | Manage via dashboard. Dynamic addition. | Overkill until 10+ sources. CRUD UI needed for management. |
| **Plugin-based (each source is a module)** | Clean separation. Each source can have custom parsing logic. Easy to contribute/share. | Most complex upfront. Must define plugin interface. Extra files to manage. |

---

## Tier 6: Application Pipeline

These decisions affect the end-to-end application process — from scoring to submission.

---

### Gap 29: Application Method

**Question:** How should the system submit applications?

| Option | For | Against |
|--------|-----|---------|
| **Human-in-the-loop report** | Full control. No risk of bad applications. User reviews and decides. | Slow. Defeats automation purpose. User must manually apply. |
| **Email application** | Automatable (SMTP). Trackable (sent folder). Works with any employer. | May land in spam. No guaranteed delivery. Can't attach to most ATS systems. |
| **Web form auto-fill** | Submits directly to ATS. Most complete submission. Uses the official channel. | Fragile — form structure changes frequently. Each ATS (Workday, Lever, Greenhouse) is different. High maintenance. |
| **API integration (LinkedIn Easy Apply, Indeed)** | Clean. Reliable. No scraping. | Limited availability. Subject to API ToS changes. May require partnership approval. |
| **Click-based apply via Playwright** | Works with any web form. User can watch the automation. Can handle multi-step forms. | Fragile. Slow. Ethical gray area. Detectable as automation. |

---

### Gap 30: Auto-Apply vs Manual Review Thresholds

**Question:** At what score thresholds should the system auto-apply, request review, or archive?

| Option | For | Against |
|--------|-----|---------|
| **Always human review** | Safe. User validated every application. No automation risk. | Slow. Defeats purpose of automation. |
| **Score > 85% auto, 60-85% review, < 60% archive** | Balanced. Best matches auto-apply. Borderline cases get human judgment. | Thresholds are arbitrary. Some 80% jobs might be perfect contextually. Risk of auto-applying to mismatches. |
| **Score > 90% auto, > 70% review, < 70% archive** | Conservative auto-apply. Only the best get auto-submitted. | May miss good opportunities at 85%. |
| **User-configurable thresholds** | User chooses their comfort level. Adaptive. Transparent. | Adds config UI/UX. User may not know what thresholds work. |

---

### Gap 31: Cover Letter Generation — Input Context

**Question:** What information should the LLM receive to write a personalized cover letter?

| Option | For | Against |
|--------|-----|---------|
| **Job title + company only** | Simple. Fast. Low token cost. | Generic cover letters. Low personalization. |
| **Job description + CV** | Highly contextual. Tailored to the specific role and your experience. | Higher token cost. Risk of including irrelevant CV details. |
| **JD + CV + company research (mission, culture)** | Maximum personalization. Shows you did your homework. | Slow (multi-LLM call). Higher cost. Company research scraping adds complexity. |
| **JD + selected CV variant (targeted for this job type)** | Targeted. Controlled. Lower cost than full CV. | User must maintain CV variants (see Gap 32). May miss relevant experience in other variants. |
| **All info: JD + full CV + company info + specific project links** | Most comprehensive. Best chance of a great letter. | Expensive tokens. Slow. May exceed context window for long CVs. |

---

### Gap 32: CV Variant Management

**Question:** How should multiple CV versions be organized and selected?

| Option | For | Against |
|--------|-----|---------|
| **Single CV for all jobs** | Simple. One file. No selection logic. | Misses opportunities. Different roles need different emphasis. |
| **Manual CV files in /cvs directory** | Simple. Git-versionable. User edits freely. | Manual selection. User must tag/name clearly. No metadata. |
| **CVs with metadata tags (category, seniority, key skills)** | System can auto-select best fit. Queryable. | User must maintain metadata. Tags may become stale. |
| **Hybrid: CV files + tagging index** | Versioned files + queryable metadata. Best of both. | Two systems to maintain. Tag index can drift from actual CV content. |
| **Modular CV building (section library)** | Build CV per job by combining sections (like Lego). Maximum targeting. | Most complex. User must write modular sections. Full-time job to maintain. |

---

### Gap 33: Cover Letter Template System

**Question:** How should cover letter structure be managed?

| Option | For | Against |
|--------|-----|---------|
| **Full LLM generation** | Most flexible. Adapts to every job. No templates needed. | Unpredictable structure. May miss important sections. Quality varies. |
| **Fixed template with LLM fill-in** | Predictable structure. Each section gets LLM-tailored content. User trusts the format. | Rigid structure. LLM may repeat itself across sections. |
| **Multi-template system (choose by job type)** | Different templates for different roles. Engineering, sales, design each get appropriate format. | Must create and maintain multiple templates. Selection logic needed. |
| **User writes template, LLM executes** | Full user control. LLM handles phrasing only. | User must create templates. Requires template-writing knowledge. |

---

### Gap 34: Duplicate Detection

**Question:** How to detect the same job posted on multiple boards or re-posted?

| Option | For | Against |
|--------|-----|---------|
| **URL deduplication** | Simple. Reliable. Zero complexity. | Same job on different URLs (LinkedIn vs Indeed) won't be caught. Same job re-posted = new URL. |
| **Title + company hash** | Catches cross-site duplicates. Fast. | Different titles for same role ("SWE" vs "Software Engineer"). Different companies (recruiters vs direct). |
| **Description fingerprint (simhash/MinHash)** | Robust. Handles minor text changes. Catches re-posts with slightly edited descriptions. | More complex. Parameter tuning needed. Description changes cross-site. |
| **Embedding similarity on descriptions** | Most robust. Understands semantic equivalence. Catches all forms. | Expensive (embedding per job). Requires threshold tuning. Slower. |
| **URL + title + company composite key** | Good balance of simplicity and coverage. | Still misses re-posts with different titles. Not foolproof. |

---

### Gap 35: Application Status Tracking

**Question:** How to track what happens after an application is submitted?

| Option | For | Against |
|--------|-----|---------|
| **Manual status updates** | Simple. User knows what happened. Zero automation complexity. | User must remember to update. Data decays quickly. |
| **Email parsing for responses** | Passive tracking. No user effort. Catches rejections, interviews, follow-ups. | Privacy — email access. Complex — employer response formats vary widely. False positives/negatives. |
| **LinkedIn integration** | Some status tracking via profile. | Limited API. Not all employers use LinkedIn for status. |
| **Hybrid: email parsing + manual updates** | Most complete. Automated catches most, manual fills gaps. | Most complex. Both systems needed. Merging data requires mapping logic. |

---

## Tier 7: Monitoring & Operations

These decisions affect observability, maintenance, and long-term operation.

---

### Gap 36: Dashboard & Visualization

**Question:** How to visualize pipeline metrics and job data?

| Option | For | Against |
|--------|-----|---------|
| **Streamlit** | Python-native. Fast to prototype. Great for data tables + charts. One-file dashboard possible. | Limited customization. Performance degrades with large datasets. Not designed for production apps. |
| **Dash (Plotly)** | More powerful. Production-grade. Rich interactivity. | Steeper learning curve. More boilerplate than Streamlit. |
| **Gradio** | Easy. Good for ML demos. Chat-like interface possible. | Less suited for data dashboards. Limited layout control. |
| **CLI + matplotlib (no web app)** | Simplest. No web server. Quick charts. | Not user-friendly. Can't share. No interactivity. |
| **Obsidian + dashboard plugin** | Leverages existing notes. Markdown-based. | Not a real dashboard. Limited visualization. Novelty approach. |

---

### Gap 37: KPI Definitions

**Question:** What key performance indicators should the system track?

| Option | For | Against |
|--------|-----|---------|
| **Pipeline funnel (URLs → Offers → Scored → Applied → Interview)** | Clear conversion tracking. Easy to understand. Standard sales funnel. | Doesn't capture quality. 100 applications but 0 interviews is bad, funnel looks good. |
| **Application quality (interview rate per source)** | Measures what matters. Shows which job boards produce results. | Slow feedback loop (weeks to get interviews). Needs application-to-interview tracking. |
| **Time-based (response time, time-to-fill)** | Actionable. Shows bottlenecks. | Needs employer cooperation (response timing). |
| **Score distribution (how many jobs at each score level)** | Shows pipeline health. Indicates if search is too broad/narrow. | Abstract — user may not know what distribution is healthy. |
| **Composite health score** | Single number. Easy to trend over time. | Opaque — hard to know what to fix. Definition of "health" is subjective. |

---

### Gap 38: Alerting & Notifications

**Question:** How should the system notify the user of important events?

| Option | For | Against |
|--------|-----|---------|
| **Console output only** | Zero setup. All info in terminal. | User must watch terminal. Misses events when away. |
| **Daily email summary** | Passive. User checks when convenient. Threaded. Archivable. | May be ignored. Spam risk. Needs SMTP setup. |
| **Desktop notification (Windows Toast)** | Immediate attention. Native Windows API. No internet needed. | Windows-only. Requires background process. Dismissed if user is away. |
| **Slack / Discord webhook** | Convenient. Mobile notifications. User already checks it. | Needs internet. Slack/Discord account. Message formatting overhead. |
| **Telegram bot** | Lightweight. Mobile. Secure. Free. | Requires Telegram account. Bot setup. Message rate limits. |
| **Multi-channel (console + preferred push)** | Covers all scenarios. User never misses critical events. | Most setup overhead. Multiple integrations to maintain. |

---

### Gap 39: Data Backup Strategy

**Question:** How to ensure job data and application history are not lost?

| Option | For | Against |
|--------|-----|---------|
| **Git for everything (DB can be committed if closed)** | Simple. Versioned. Free (GitHub). | Can't commit SQLite while in use. Git history grows large with DB binary diffs. |
| **Manual SQLite dump + git** | Clean backup. Versioned. User controls schedule. | Requires manual step — easily forgotten. |
| **Automated scheduled dump (Task Scheduler)** | Set and forget. Regular cadence. | Recovery process is rarely tested. Backup may be corrupt and you won't know. |
| **Cloud sync (OneDrive, Google Drive)** | Automatic. Off-site. Free (within storage limits). | Privacy concerns. DB may sync while in use (corruption risk). Conflicts if opened on multiple devices. |

---

### Gap 40: Data Retention Policy

**Question:** How long should different types of data be kept?

| Option | For | Against |
|--------|-----|---------|
| **Keep everything indefinitely** | Full historical analysis. No data loss. Simple — no deletion logic. | Storage grows unbounded. Privacy risk (job listings may contain personal data of others). |
| **Auto-delete raw listings after 30 days** | Lean database. Privacy-friendly. | Can't re-analyze old listings with improved scoring. Historical trends lost. |
| **Keep metadata forever, delete raw content after X days** | Trend analysis possible. Storage efficient. Privacy preserved. | Complex logic — what is metadata vs content? Can't re-extract if parsing improved. |
| **Archive (export to JSON/Parquet) then delete from live DB** | Historical data available offline. Live DB stays fast. Best of both. | Export automation needed. Archived data is read-only. Re-importing is extra work. |

**Impact:** GDPR compliance if processing EU job data. Consider privacy laws if scraping personal profiles.

---

## Tier 8: Security & Compliance

These decisions affect data safety, privacy, and legal exposure.

---

### Gap 41: Credential & Secret Storage

**Question:** How to securely store API keys, email credentials, and job portal passwords?

| Option | For | Against |
|--------|-----|---------|
| **.env file (gitignored)** | Standard. Simple. Works with python-dotenv. Easy to edit. | Plaintext on disk. Can be accidentally copied/shared. No encryption at rest. |
| **Windows Credential Manager** | OS-level encrypted storage. No plaintext file. Access controlled by user account. | Windows-only. API is less ergonomic. Backup/restore is manual. |
| **Keyring library (cross-platform)** | Uses OS keychain (Windows Credential Manager, macOS Keychain, Linux secret-tool). Encrypted. | Each platform works differently. Debugging is harder. Can't easily view/edit stored secrets. |
| **Encrypted config file (e.g., using cryptography library)** | Portable. Encrypted at rest. Single file to manage. | Key management — where do you store the encryption key? Chicken-and-egg problem. |
| **Prompt user at runtime** | Most secure. Secrets never stored on disk. | User must enter every session — friction. Can't run unattended (scheduled scraping). |

---

### Gap 42: Personal Data Handling & Privacy

**Question:** How to handle personal data (CVs, cover letters, application history) safely?

| Option | For | Against |
|--------|-----|---------|
| **All data local, no external services** | Complete privacy. No data leaves machine. GDPR compliant by default. | Can't use cloud LLMs, email integration, or API-based applications. |
| **Anonymize before external calls** | Protects identity. Still benefits from cloud services. | Anonymization may reduce context quality for LLM. Additional processing step. |
| **Explicit consent per data type** | Best practice for GDPR. User knows what goes where. | Friction in setup process. Solo user may find it annoying. |
| **Default local, opt-in for each external service** | Private by default. User consciously enables each service. Most ethical. | More setup steps. User may not know what each service does with their data. |

---

### Gap 43: CAPTCHA Handling

**Question:** How to handle CAPTCHAs when scraping job boards?

| Option | For | Against |
|--------|-----|---------|
| **Avoid CAPTCHA-prone sites** | Simplest. No solving needed. Zero cost. | Limits job sources. Many major boards use CAPTCHAs. |
| **Manual interrupt — user solves when hit** | Free. User has full control. No third-party services. | Breaks automation flow. Requires user presence during scraping. |
| **2Captcha / Capsolver API** | Affordable (~$1/1000 solves). API-based. Works with most CAPTCHA types. | Cost at scale. Sends CAPTCHA images to third party. Some sites detect automated solving. |
| **Browser stealth + timing to avoid CAPTCHA triggers** | Prevents CAPTCHAs from appearing. No solving needed. | Not reliable — sites update detection methods. Arms race with anti-bot systems. |
| **Use official APIs / RSS feeds when available** | No CAPTCHAs. Legal. Reliable. | Limited availability. Less data than full scraping. |

---

## Tier 9: Agent Operational

These decisions affect how AI agents interact with and maintain this project.

---

### Gap 44: Task Queue & Session Management

**Question:** How should the AI agent's task queue be structured?

| Option | For | Against |
|--------|-----|---------|
| **Single Next_build.md at root** | Simple. Follows Grey Eye convention. One file to check. | Mixes project tasks with infra tasks. Gets long over time. |
| **Per-project next_build.md** | Focused. Clear ownership. Only relevant tasks visible. | Must check multiple files. Easy to miss one project's updates. |
| **Global + per-project (both)** | Global for cross-project, project for specific. Best overview. | Duplication. Sync needed when completing tasks. More files to maintain. |
| **Task management via TodoWrite in session** | Always visible in session. No file management. Great for current session. | Lost when session ends. Not persistent for next session. No history. |

---

### Gap 45: Custom Subagent Roles for Job-Finder

**Question:** What specialized subagent roles should be defined beyond built-in agents?

| Option | For | Against |
|--------|-----|---------|
| **Use built-in agents only** | Zero config. No extra files. Standard interface. | Not optimized for job-finder workflow. May miss domain-specific needs. |
| **Define mda-analyst only** | One custom agent for gap analysis. Covers the most domain-specific need. | Minimal customization — other tasks use generic agents. |
| **Define full job-finder agent suite** | Scraper-analyst, matcher-agent, application-agent, monitor-agent. Maximum optimization. | High maintenance. Many agent files to create and update. Overhead outweighs benefit for a small project. |
| **Hybrid: built-in for common, custom for job-finder-specific** | Best balance. Custom where it matters. Standard where adequate. | Harder to document when to use which. Boundary between built-in and custom is fuzzy. |

---

### Gap 46: Human-in-the-Loop via Agent

**Question:** How should the AI agent handle decisions that require human judgment?

| Option | For | Against |
|--------|-----|---------|
| **Agent asks for every decision** | Safe. User controls all outcomes. No surprises. | Slow. Frustrating for the user. Defeats agent autonomy. |
| **Agent decides and reports after** | Fast. Agent is useful. User can audit later. | Agent may make wrong decisions. User may miss important issues until too late. |
| **Agent decides with configurable guardrails** | Agent acts autonomously within bounds. User sets rules upfront. Escalates when uncertain. | Requires well-defined guardrails. Edge cases still need escalation logic. |
| **Agent acts, user can override in review** | Fast + safe. Agent does the work. User validates batch. | Review step can be backlogged. User may rubber-stamp without checking. |

---

### Gap 47: Memory & Task Logging Format

**Question:** What should task-completed/ entries look like for job-finder?

| Option | For | Against |
|--------|-----|---------|
| **Standard Grey Eye format** | Consistent across all projects. Easy to audit. Established template. | Doesn't capture job-finder-specific metrics (jobs found, applied, etc.). |
| **Job-finder specific format** | Captures domain metrics. Rich pipeline data. Self-documenting. | Inconsistent with other Grey Eye projects. Harder to cross-reference. |
| **Hybrid: standard header + domain-specific section** | Consistent where it matters. Rich where it adds value. | More to write per entry. Two sections to maintain. |
| **Auto-generated report from DB** | No manual writing. Always accurate. Comprehensive. | No narrative context — data without explanation. Lacks decisions and reasoning. |

---

### Gap 48: Agent Project Context Loading

**Question:** How should the agent load relevant context at session start?

| Option | For | Against |
|--------|-----|---------|
| **Read everything every session** | Always fully informed. No context gaps. | Wastes tokens on unchanged context. Session starts slower. |
| **Read latest memory + Next_build only** | Efficient. Focused on what changed. Fast session start. | May miss stale-but-still-relevant context. Agent may act on outdated info. |
| **Memory-based selective loading** | Agent reads Nth-level memory to calibrate context depth. Efficient and informed. | Complex to implement. Hard to determine the right context depth automatically. |
| **Hybrid: always read Next_build + latest 2 memory entries, load rest on demand** | Efficient + thorough. Context loaded as needed. | On-demand loading requires agent to recognize when more context is needed. |

---

## Gap Dependency Map

```
Gap 1 (Database Engine) ──affects──> Gap 2 (Schema), Gap 30 (Backup)
Gap 6 (Scraping Stack) ──affects──> Gap 7 (Text Extraction), Gap 25 (Anti-Blocking), Gap 26 (Rate Limits)
Gap 11 (Scoring Algorithm) ──affects──> Gap 12 (Embeddings), Gap 14 (Weights), Gap 16 (Negative Filter)
Gap 17 (LLM Provider) ──affects──> Gap 19 (Prompt Management), Gap 20 (Cost Tracking), Gap 33 (Cover Letters)
Gap 29 (Application Method) ──affects──> Gap 30 (Auto-Apply Thresholds), Gap 35 (Status Tracking)
Gap 36 (Dashboard) ──affects──> Gap 37 (KPIs), Gap 38 (Alerting)
```

---

*This document was produced by the mda-analyst subagent and should be reviewed and updated as the project evolves and the user learns more about the domain.*
