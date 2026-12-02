# M4 Dependency Graph

## Module Dependencies

```
src/boards/base.py
    └── (stdlib: abc, dataclasses)

src/boards/__init__.py
    └── src/boards/base.py

src/boards/indeed.py
    ├── src/boards/base.py
    ├── requests
    └── bs4 (BeautifulSoup)

src/find_offer.py
    ├── src/boards/__init__.py
    ├── src/boards/base.py
    ├── src/db/connection.py
    ├── src/db/schema.py
    └── sqlalchemy
```

## Test Dependencies

```
tests/test_boards_base.py
    ├── src/boards/base.py
    ├── src/boards/__init__.py

tests/test_boards_indeed.py
    ├── src/boards/indeed.py
    ├── requests (mocked)
    ├── time
    └── tests/fixtures/indeed/*.html

tests/test_find_offer.py
    ├── src/find_offer.py
    ├── src/boards/base.py
    ├── sqlalchemy
    └── unittest.mock
```

## Milestone Dependencies

```
M1 (DB schema) ──► M2 (config) ──► M2.1 (fixes) ──► M4 (ingestion)
                                           │
M3 (models) ───────────────────────────────┘ (no dep on M3)
                                                    │
                                                    ▼
                                              M5 (search)
                                                    │
                                                    ▼
                                              M6 (extraction)
                                                    │
                                                    ▼
                                              M7 (scoring)
```
