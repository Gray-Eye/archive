# 1-line: Implemented M3 — Ollama client (ping/generate/embed with tenacity retries), FAISS index wrapper, MiniLM embedder, and structured job extraction — 36 tests all GREEN

## Task
M3: Local Model Integration Layer

## What Was Done

### Files Created
- `src/models/__init__.py` — exports OllamaClient, ModelUnavailableError, FAISSIndex, MiniLMEmbedder
- `src/models/base.py` — OllamaClient with ping/generate/embed, tenacity retries (3 attempts, exponential backoff), ModelUnavailableError
- `src/models/embeddings.py` — FAISSIndex (IndexIDMap, add/search/save/load), MiniLMEmbedder (lazy-loaded sentence-transformers)
- `src/models/extractor.py` — JobPosting pydantic model, EXTRACTION_PROMPT, extract_job_posting with retry on different temperature

### Tests Created
- `tests/test_models_base.py` — 12 tests: ping (4), generate (5), embed (3)
- `tests/test_models_embeddings.py` — 12 tests: FAISS (8), MiniLM (4)
- `tests/test_models_extractor.py` — 12 tests: JobPosting (3), parse (5), extract (4)

### Packages Installed
- `sentence-transformers 5.6.0`
- `faiss-cpu 1.14.3`
- `scikit-learn 1.9.0`
- `httpx 0.28.1`
- `torch 2.12.1` (dependency)

### Environment Notes
- Ollama running on localhost:11434 with 8 models available (phi3, qwen3.5:9b, gemma-4-e2b-it, etc.)
- `all-MiniLM-L6-v2` already downloaded via GE_light project at `GE_light/models/all-MiniLM-L6-v2/` — reusable
- RTX 2060 GPU available but PyTorch installed CPU-only (Ollama handles GPU for inference)
- No cross-project database overlap with GE_light verified

### Key Decisions
| Decision | Choice | Rationale |
|----------|--------|-----------|
| Ollama API client | httpx + tenacity | Simple sync HTTP, retry on network errors |
| Error handling | Explicit status code checks | httpx.Response(200,...) mocks don't support raise_for_status() |
| FAISS index | IndexIDMap | Maps offer IDs to vectors, supports upsert |
| MiniLM loading | Lazy (on first encode) | Avoids long import times, cache_dir for reuse |
| Extraction retry | 0.3 → 0.7 temperature | First try precise, second try creative on failure |
| tenacity reraise | reraise=True | Exposes original exception to callers |

### Test Results
- 36/36 tests GREEN
- M3 coverage: base 92%, embeddings 94%, extractor 100%
- Overall coverage: 79% (stub files from M4-M11 not yet implemented)

## Next
M4: Ingestion Pipeline (Indeed scraper, find_offer orchestrator)
