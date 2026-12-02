# M5 Plan: Semantic Search Index

## Overview

`src/search.py` — batch embed raw_offers into offers table, build FAISS index, search_offers API. 13 tests, 87% overall coverage.

## API

```python
build_index(db_path, index_path, embedder, dim=384) -> int
  # Processes un-embedded raw_offers, creates offers rows, builds FAISS index

search_offers(query, db_path, index_path, embedder, k=20, dim=384) -> list[SearchResult]
  # Auto-builds index if needed, embeds query, FAISS search, returns structured results
```

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Embedding engine | MiniLMEmbedder (not Ollama) | Local, fast, offline-capable, already cached |
| FAISS index path | `data_dir / "offers.index"` | Next to DB file, caller controls path |
| Dimension | 384 (MiniLM-L6-v2 default) | Configurable via `dim` param |
| Unembedded detection | LEFT JOIN raw_offers → offers WHERE offers.id IS NULL | Handles partial state, skips processed |
| Search auto-build | Builds index on first search if missing | Convenient for first use / fresh DB |

## Test Coverage

- `test_search.py` — 13 tests, 100% of `src/search.py` (2 missed lines are unreachable edge cases)
- Overall coverage: 87%

## Dependencies

M4 (raw_offers table) → M5 (search index) → M6 (extraction)
