# M3 Plan: Local Model Integration Layer

## Scope

M3 provides the local model infrastructure for job-finder. Three sub-modules:

| Sub-module | File | Role |
|------------|------|------|
| **Ollama Client** | `src/models/base.py` | HTTP client for Ollama API — ping (health), generate (text completion), embed (vector embedding). Tenacity retries with exponential backoff. |
| **Embeddings** | `src/models/embeddings.py` | FAISSIndex wrapper (IndexIDMap, L2 distance, save/load to disk) + MiniLMEmbedder (lazy-loaded sentence-transformers, cache_dir support). |
| **Extractor** | `src/models/extractor.py` | JobPosting pydantic model, EXTRACTION_PROMPT for structured JSON extraction via Ollama, two-temperature retry strategy. |

## Architecture

```
User Code
    │
    ├── OllamaClient.ping()  ──────────▶ GET  http://localhost:11434/
    ├── OllamaClient.generate(prompt) ──▶ POST http://localhost:11434/api/generate
    ├── OllamaClient.embed(text)  ──────▶ POST http://localhost:11434/api/embeddings
    │
    ├── MiniLMEmbedder.encode(text) ────▶ sentence-transformers (local, no network)
    │
    ├── FAISSIndex.add(embedding, id) ──▶ faiss.IndexIDMap.add_with_ids()
    ├── FAISSIndex.search(query, k)  ───▶ faiss.IndexIDMap.search() → [(id, distance)]
    ├── FAISSIndex.save(path) ──────────▶ faiss.write_index()
    └── FAISSIndex.load(path) ──────────▶ faiss.read_index()

Extractor:
    extract_job_posting(text, client, model)
        │
        ├── client.generate(temp=0.3)  ──▶ _parse_response() → JobPosting
        └── on failure ──▶ client.generate(temp=0.7) → _parse_response() → JobPosting
                           └── on failure ──▶ JobPosting() (empty default)
```

## How to Use

```python
from src.models import OllamaClient, FAISSIndex, MiniLMEmbedder
from src.models.extractor import extract_job_posting

# Ollama health check
client = OllamaClient()
if not client.ping():
    raise RuntimeError("Ollama not running")

# Generate text
response = client.generate("Explain Python decorators", model="phi3")

# Embed via Ollama
vector = client.embed("Software engineer needed", model="gemma4")

# Embed via MiniLM (local, no Ollama needed)
minilm = MiniLMEmbedder(cache_dir="GE_light/models/all-MiniLM-L6-v2")
vec = minilm.encode("Senior Python developer")

# FAISS index
index = FAISSIndex(dim=384)
index.add(vec, offer_id=1)
results = index.search(minilm.encode("Python backend"), k=5)

# Structured extraction
posting = extract_job_posting(
    "Senior Python Dev at Acme, Berlin...",
    client=client,
    model="phi3"
)
print(posting.title, posting.required_skills)
```

## Dependencies

| Package | Version | Why |
|---------|---------|-----|
| `httpx` | >=0.28 | HTTP client for Ollama API |
| `tenacity` | >=8.0 | Retry logic for network calls |
| `faiss-cpu` | >=1.14 | Vector similarity search |
| `sentence-transformers` | >=3.0 | Local embedding fallback |
| `scikit-learn` | >=1.5 | MiniLM dependency |
| `numpy` | >=1.26 | Array operations for embeddings |
| `pydantic` | >=2.0 | JobPosting model |

**Environment:**
- Ollama server running (default: `http://localhost:11434`)
- Models available: `phi3` (fast extraction), `gemma4` (high-quality embedding/generation)
- GPU: optional — Ollama handles GPU inference; sentence-transformers runs CPU-only by default
