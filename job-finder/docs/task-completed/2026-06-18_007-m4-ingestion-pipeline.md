# 1-line: M4 — BoardScraper ABC, Indeed scraper, find_offer orchestrator, 21 tests, 82/82 full regression GREEN, 84% coverage.

## Changes

### Created
- `src/boards/__init__.py` — BOARD_REGISTRY, register_board(), get_scraper()
- `src/boards/base.py` — RawOffer dataclass + BoardScraper(ABC)
- `src/boards/indeed.py` — Indeed(BoardScraper) with BS4 parsing, robots.txt, 2-5s delay, pagination
- `src/find_offer.py` — scan_all_boards() orchestrator with single-engine reuse
- `tests/fixtures/indeed/` — 4 HTML fixtures (empty, single, paginated, detail)
- `tests/test_boards_base.py` — 9 tests (RawOffer, ABC contract, registration)
- `tests/test_boards_indeed.py` — 8 tests (search, pagination, delay, robots, errors)
- `tests/test_find_offer.py` — 5 tests (count, insert, empty, duplicates, fields)
- `docs/plans/M4-plan.md`, `docs/plans/M4-decision-tree.md`, `docs/plans/M4-dependency-graph.md`

### Modified
- `src/db/connection.py` — str/Path union types in get_engine, get_db, init_db; skip mkdir for :memory:
- `src/find_offer.py` — complete rewrite from stub to orchestrator
- `tests/conftest.py` — (not modified, but verified compatible)

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Board adapter | ABC from day 1 | Next_build design, tiny cost, pays off |
| v1 boards | 1 (Indeed) | Validate pipeline first |
| Mock approach | Manual HTML fixtures | Zero deps, deterministic |
| DB engine strategy | Reuse from init_db | Consistent WAL mode, in-memory safe |
| Test DB | tmp_path file for read-tests | :memory: is connection-isolated |

## Test Results

- 21 new tests, all GREEN
- Full regression: 82/82 pass
- Coverage: overall 84%, boards 100%/96%, find_offer 92%

## Next

M5: Semantic Search Index — FAISS batch embedding of raw offers, search_offers() API.
