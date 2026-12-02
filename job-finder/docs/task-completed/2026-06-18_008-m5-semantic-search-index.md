# 1-line: M5 — src/search.py (build_index + search_offers), 13 tests, 95/95 full regression GREEN, 87% coverage.

## Changes

### Created
- `src/search.py` — `build_index()`, `search_offers()`, `SearchResult` dataclass
- `tests/test_search.py` — 13 tests (8 build_index + 5 search_offers)
- `docs/plans/M5-plan.md`, `docs/plans/M5-decision-tree.md`
- `docs/task-completed/2026-06-18_008-m5-semantic-search-index.md`

### Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Embedding | MiniLMEmbedder | Local, fast, cached |
| Index lifecycle | On-demand + auto-build | Simple, caller controls |
| Unembedded detection | LEFT JOIN raw→offers | Handles partial state |
| Auto-build on search | Yes if file missing | Convenient first use |

## Test Results

- 13 new tests, all GREEN
- Full regression: 95/95 pass
- Coverage: overall 87%, search.py 97%

## Next

M6: Structured Extraction — extract_offers() using LLM extractor, update offers rows.
