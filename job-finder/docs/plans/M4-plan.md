# M4 Plan: Ingestion Pipeline

## Overview

BoardScraper ABC → Indeed scraper → orchestrator → raw_offers table. 21 tests, 84% coverage.

## Files Created

| File | Lines | Purpose |
|------|-------|---------|
| `src/boards/__init__.py` | 14 | Package init, BOARD_REGISTRY, register_board(), get_scraper() |
| `src/boards/base.py` | 9 | RawOffer dataclass, BoardScraper(ABC) |
| `src/boards/indeed.py` | 67 | Indeed(BoardScraper) — search, get_detail, robots.txt, 2-5s delay |
| `src/find_offer.py` | 28 | scan_all_boards() — iterate scrapers → store in raw_offers |

## Test Files

| File | Tests | Coverage |
|------|-------|----------|
| `tests/test_boards_base.py` | 9 | 100% |
| `tests/test_boards_indeed.py` | 8 | 96% |
| `tests/test_find_offer.py` | 5 | 92% |

## Implementation Steps

1. Write tests first (RED) — 18 tests, all failing (ModuleNotFoundError)
2. Implement base.py — RawOffer dataclass + BoardScraper ABC
3. Implement indeed.py — BS4 parsing, polite delays, robots.txt
4. Implement find_offer.py — Orchestrator with engine reuse
5. Fix in-memory DB issue — `init_db` handles `str` paths, engine reused across inserts
6. Add registration tests + duplicate URL test
7. Full regression: 82 tests, all GREEN

## Key Fixes During Implementation

| Issue | Root Cause | Fix |
|-------|-----------|-----|
| Duplicate results | max_pages=5 default | Pass max_pages=1 in test |
| URL params not captured | requests.get(url, params=...) wraps URL | Check kwargs['params'] in test |
| Delay test skipped | empty fixture triggered break | Use non-empty fixture |
| in-memory DB isolation | init_db + get_db create separate engines | Reuse engine from init_db |
| str path crash | init_db expects Path | Handle str input in init_db |

## Verification

- [x] 21 test files pass (9+8+5)
- [x] Full regression: 82/82 pass
- [x] Coverage: overall 84%, boards 100%/96%, find_offer 92%
- [x] All warnings reviewed (deprecated utcnow — pre-existing)
