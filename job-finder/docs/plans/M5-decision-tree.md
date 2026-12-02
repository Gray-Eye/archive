# M5 Decision Tree: Semantic Search Index

## Q1: Embedding engine for search?

```
Q: Which embedding engine powers semantic search?
├─ A: MiniLMEmbedder (chosen)
│   └─ → Local, fast, 384-dim, already cached from GE_light
├─ B: Ollama embeddings API
│   └─ → GPU-accelerated, but adds network dep and latency
└─ C: Both with fallback
    └─ → Complex, benefits unclear
```

## Q2: FAISS index lifecycle?

```
Q: When to build/rebuild the FAISS index?
├─ A: On-demand (build_index + auto-build in search) (chosen)
│   └─ → Simple, caller controls timing
├─ B: Always rebuild on search
│   └─ → Wasteful for large indices
└─ C: Incremental update per new offer
    └─ → Efficient but complex with FAISS IDMap
```

## Q3: Search result format?

```
Q: What does search return?
├─ A: Structured SearchResult dataclass (chosen)
│   └─ → Clean API, typed fields, easy to use
├─ B: Raw tuples from DB
│   └─ → Fragile, callers must know column order
└─ C: dicts
    └─ → Typeless, harder to document
```

## Q4: How to detect un-embedded offers?

```
Q: Which raw_offers need embedding?
├─ A: LEFT JOIN → WHERE offers.id IS NULL (chosen)
│   └─ → SQL-level, handles partial state
├─ B: raw_offers.status = "pending"
│   └─ → Simple but status may be stale
└─ C: Check offers.embedding IS NULL
    └─ → Only works if offers row exists already
```

## Q5: Index auto-rebuild on search?

```
Q: Should search_offers auto-build the index?
├─ A: Yes, if index file missing (chosen)
│   └─ → Convenient for first use, no extra step
├─ B: No, caller must build first
│   └─ → Explicit, but more friction
└─ C: Rebuild if offers table changed since last build
    └─ → Best UX but needs tracking (hash/mtime)
```
