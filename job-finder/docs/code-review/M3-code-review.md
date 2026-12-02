# M3 Code Review — job-finder Models Layer

**Reviewer:** Grey Eye code-reviewer agent  
**Date:** 2026-06-18  
**Status:** CHANGES REQUESTED

---

## Scope

Files reviewed:

| File | Lines | Purpose |
|------|-------|---------|
| `src/models/__init__.py` | 9 | Package init, exports |
| `src/models/base.py` | 106 | OllamaClient with tenacity retries, ping/generate/embed |
| `src/models/embeddings.py` | 86 | FAISSIndex wrapper + MiniLMEmbedder |
| `src/models/extractor.py` | 66 | JobPosting pydantic model, extract_job_posting function |
| `tests/test_models_base.py` | 115 | 12 tests for OllamaClient |
| `tests/test_models_embeddings.py` | 99 | 12 tests for FAISSIndex + MiniLMEmbedder |
| `tests/test_models_extractor.py` | 131 | 12 tests for JobPosting + extract_job_posting |

Also checked: `src/config.py`, `src/db/connection.py`, `requirements.txt`, project directory structure.

---

## 1. CRITICAL ISSUES (Must Fix)

### [CRITICAL] faiss-cpu missing from requirements.txt

**File:** `requirements.txt` (entire file)  
**Imported in:** `src/models/embeddings.py:19,46,52`

**Issue:** `embeddings.py` imports `faiss` at lines 19, 46, and 52, but `faiss-cpu` is **not listed** in `requirements.txt`. The `sentence-transformers` package does not guarantee `faiss` as a transitive dependency — it is optional. Running `pip install -r requirements.txt` will produce a `ModuleNotFoundError: No module named 'faiss'` at runtime.

**Fix:**  
```txt
# Vector search
faiss-cpu
```

Add this to `requirements.txt` in the NLP & Extraction or a new section.

---

### [CRITICAL] Missing public exports in package `__init__.py`

**File:** `src/models/__init__.py`  
**Lines:** 1–9

**Issue:** The package init exports `OllamaClient`, `ModelUnavailableError`, `FAISSIndex`, and `MiniLMEmbedder`, but **omits** `extract_job_posting`, `JobPosting`, and `EXTRACTION_PROMPT` from `src.models.extractor`. Any code doing `from src.models import JobPosting` or `from src.models import extract_job_posting` will fail with an `ImportError`.

```python
# Current (incomplete):
__all__ = [
    "OllamaClient",
    "ModelUnavailableError",
    "FAISSIndex",
    "MiniLMEmbedder",
]
```

**Fix:**  
```python
from src.models.base import ModelUnavailableError, OllamaClient
from src.models.embeddings import FAISSIndex, MiniLMEmbedder
from src.models.extractor import EXTRACTION_PROMPT, JobPosting, extract_job_posting

__all__ = [
    "OllamaClient",
    "ModelUnavailableError",
    "FAISSIndex",
    "MiniLMEmbedder",
    "JobPosting",
    "extract_job_posting",
    "EXTRACTION_PROMPT",
]
```

---

## 2. HIGH ISSUES (Should Fix)

### [HIGH] Unused `_id_map` in FAISSIndex

**File:** `src/models/embeddings.py`  
**Lines:** 10, 21, 30

**Issue:** `self._id_map` is written in `add()` at line 30 (`self._id_map[offer_id] = self._index.ntotal`) but is **never read** anywhere in the codebase. This is dead code. The `IndexIDMap` already tracks the mapping internally — the `search()` method returns offer_ids directly via `indices[0]`.

Having unused state creates cognitive overhead and can mask bugs (e.g., if the map gets out of sync with the actual index).

**Fix:** Remove `_id_map` entirely:

```python
class FAISSIndex:
    def __init__(self, dim: int = 384):
        self.dim = dim
        self._index = None

    def _create_new(self):
        import faiss
        self._index = faiss.IndexIDMap(faiss.IndexFlatL2(self.dim))

    def add(self, embedding: np.ndarray, offer_id: int) -> None:
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        if self._index is None:
            self._create_new()
        ids = np.array([offer_id], dtype=np.int64)
        self._index.add_with_ids(embedding, ids)
        # No _id_map needed — IndexIDMap handles this internally
```

---

### [HIGH] Inconsistent default model names across the codebase

**Files:** `src/models/base.py:55`, `src/models/extractor.py:39`, `src/config.py:31`

**Issue:** Three different model defaults:

| Location | Default Model | Line |
|----------|--------------|------|
| `OllamaClient.generate()` | `gemma4` | base.py:55 |
| `extract_job_posting()` | `phi3` | extractor.py:39 |
| `Settings.ollama_model` | `gemma3:4b` | config.py:31 |

This creates runtime confusion — a developer reading `settings.ollama_model` expects `gemma3:4b`, but `OllamaClient` will silently use `gemma4` if no model is passed, and the extractor defaults to `phi3`.

**Fix:** Choose one canonical default (recommended: a reliable small local model like `gemma3:4b` or `phi3`) and define it in one place:

```python
# src/models/constants.py or at the top of base.py
DEFAULT_GENERATE_MODEL = "gemma3:4b"
DEFAULT_EMBED_MODEL = "gemma3:4b"
```

Then reference these consistently:

```python
# base.py
def generate(self, prompt: str, model: str | None = None, ...) -> str:
    if not model:
        model = DEFAULT_GENERATE_MODEL

# extractor.py
def extract_job_posting(..., model: str = DEFAULT_GENERATE_MODEL, ...):

# config.py
ollama_model: str = DEFAULT_GENERATE_MODEL
```

---

### [HIGH] No dimension validation in FAISSIndex.add()

**File:** `src/models/embeddings.py`  
**Lines:** 23–30

**Issue:** If a caller creates `FAISSIndex(dim=10)` and passes a 384-dimensional vector, FAISS will throw an opaque C++ level error. The gap between `config.py`'s `embedding_dim: int = 384` and `FAISSIndex`'s default `dim: int = 384` is fragile — nothing enforces they stay in sync.

**Fix in code — add dimension validation:**

```python
def add(self, embedding: np.ndarray, offer_id: int) -> None:
    if embedding.shape[-1] != self.dim:
        raise ValueError(
            f"Embedding dimension {embedding.shape[-1]} does not match "
            f"index dimension {self.dim}"
        )
    if embedding.ndim == 1:
        embedding = embedding.reshape(1, -1)
    ...
```

**Fix in tests — add a mismatch test:**

```python
def test_add_raises_on_dimension_mismatch(self):
    from src.models.embeddings import FAISSIndex
    index = FAISSIndex(dim=384)
    wrong = np.random.randn(10).astype(np.float32)
    with pytest.raises(ValueError, match="dimension"):
        index.add(wrong, offer_id=1)
```

---

## 3. MEDIUM ISSUES (Consider Fixing)

### [MEDIUM] Redundant inner try/except with tenacity

**File:** `src/models/base.py`  
**Lines:** 69–72 (generate), 101–104 (embed)

**Issue:** The `generate()` and `embed()` methods contain:

```python
try:
    response = httpx.post(...)
    ...
except httpx.TimeoutException:
    raise         # <-- caught and immediately re-raised
except httpx.ConnectError:
    raise         # <-- caught and immediately re-raised
```

These blocks catch exceptions that the `@retry` decorator is already configured to catch (`retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError))`). The inner try/except adds zero value — tenacity sees the re-raised exception and handles the retry logic. The code would be cleaner without them.

Additionally, the `except Exception as e: raise ModelUnavailableError(...)` at lines 73–74 and 105–106 would **swallow** the retriable exceptions if tenacity ever stopped retrying for any reason, replacing a meaningful exception with a generic `ModelUnavailableError`.

**Fix:** Remove the redundant exception handlers:

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=2, max=10),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
    reraise=True,
)
def generate(self, prompt: str, model: str | None = None, ...) -> str:
    if not model:
        model = "gemma4"
    payload = self._build_generate_payload(prompt, model, temperature, max_tokens)
    response = httpx.post(
        self._url("api/generate"), json=payload, timeout=self.timeout_generate,
    )
    if response.status_code != 200:
        raise ModelUnavailableError(
            f"Ollama generate failed: {response.status_code} {response.text}"
        )
    data = response.json()
    return data.get("response", "")
```

---

### [MEDIUM] Extractor silently fails on non-JSON 
