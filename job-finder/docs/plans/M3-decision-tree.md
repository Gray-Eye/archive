# M3 Decision Tree: Local Model Integration

## 1. Embedding source: Ollama API vs MiniLM (sentence-transformers)

```
Q: Which model should generate embeddings for job offers?
├─ A: Ollama API (client.embed)
│   └─ Reason: Already running, GPU-accelerated, zero additional setup. Best for
│      small-to-medium corpuses where Ollama is already serving prompts.
└─ B: MiniLMEmbedder (sentence-transformers)
    └─ Reason: Lightweight (80MB model), no network dependency, fast on CPU,
       cache-dir reusable from GE_light. Best for offline operation or when Ollama
       model is busy with generation.
```

**Resolution:** Both coexist. Embeddings module exports both. User picks per use case. Default path uses MiniLM for embedding (fast, cheap), Ollama for generation (quality).

---

## 2. HTTP library: httpx vs openai Python library

```
Q: Which library should talk to the Ollama API?
├─ A: httpx
│   └─ Reason: Ollama API is OpenAI-compatible but not identical. httpx gives full
│      control over endpoints (api/generate, api/embeddings), status codes, and
│      timeouts. Works with tenacity retries directly. No abstraction leaks.
└─ B: openai library
│   └─ Reason: Standardized interface, automatic retry, streaming support. But
│      requires extra config to point at localhost, doesn't map cleanly to
│      Ollama-specific endpoints (api/tags, api/embeddings vs api/embed).
```

**Resolution:** httpx. Direct API control, no adapter overhead, explicit error handling.

---

## 3. Temperature strategy for extraction

```
Q: What temperature should the extraction prompt use?
├─ A: Low temperature (0.3) first, higher (0.7) on retry
│   └─ Reason: Low temp = deterministic, precise JSON output. If parsing fails
│      (wrong format, hallucinated fields), higher temp gives the model a
│      "second chance" with more creative freedom. Falls back to empty JobPosting
│      if both fail.
└─ B: Single temperature always
    └─ Reason: Simpler code, one less branch. But misses recovery path — a single
       failure means the offer is lost forever.
```

**Resolution:** Dual-temperature retry. 0.3 → 0.7 → empty default. Optimizes for extraction rate.

---

## 4. Vector search: FAISS vs brute-force (numpy)

```
Q: How should we search for similar offers?
├─ A: FAISS (IndexIDMap with IndexFlatL2)
│   └─ Reason: FAISS is already installed. IndexIDMap maps integer offer IDs to
│      vectors natively, supports L2 distance, disk save/load. Fast for up to
│      1M vectors. No build tools needed — faiss-cpu is pure wheels.
└─ B: Brute-force numpy (compute all-vs-all distances)
    └─ Reason: Zero dependencies. Fine for <10K vectors at query time. But
       O(n*d) per search is wasteful, and no built-in persistence.
```

**Resolution:** FAISS. Already installed, proper persistence, native ID mapping.

---

## 5. Model loading: lazy vs eager

```
Q: When should MiniLM/sentence-transformers load?
├─ A: Lazy (on first encode() call)
│   └─ Reason: sentence-transformers takes 1-3 seconds and 1-2GB RAM to load.
│      Lazy loading means importing src.models doesn't block. If MiniLM is never
│      used (all embedding via Ollama), we save startup time and memory.
└─ B: Eager (on __init__)
    └─ Reason: First encode() call is predictable in latency. Eager loading
       makes errors surface immediately at construction time. Simpler code.
```

**Resolution:** Lazy. Minimizes import-time cost, keeps CLI startup fast.
