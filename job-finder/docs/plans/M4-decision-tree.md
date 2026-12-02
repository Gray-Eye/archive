# M4 Decision Tree: Ingestion Pipeline

## Q1: Board adapter pattern?

```
Q: How to structure board scrapers?
├─ A: ABC + concrete classes (chosen)
│   └─ → Already designed in Next_build.md, tiny cost, pays off at 2nd board
├─ B: Concrete class only
│   └─ → Simpler but no extensibility, YAGNI argument
└─ C: Config-driven single scraper
    └─ → Complex config, loses per-board customization
```

## Q2: v1 board count?

```
Q: How many boards for v1?
├─ A: 1 (Indeed) (chosen)
│   └─ → Validate end-to-end pipeline first
├─ B: 2-3 boards
│   └─ → Tests adapter pattern but doubles initial work
└─ C: 5+ boards
    └─ → Massive upfront effort, no validated pipeline yet
```

## Q3: Scraper testing approach?

```
Q: How to test scraper code?
├─ A: Manual HTML fixtures in tests/fixtures/ (chosen)
│   └─ → Zero deps, deterministic, no external services
├─ B: VCR.py cassettes
│   └─ → Recorded real responses but adds dep + complexity
└─ C: Integration tests only (real HTTP)
    └─ → Flaky, depends on network + Indeed availability
```

## Q4: In-memory vs file DB for tests?

```
Q: How to handle test DB lifecycle?
├─ A: tmp_path file DB + shared engine (chosen)
│   └─ → Survives across connections, easy cleanup
├─ B: :memory: with shared engine
│   └─ → Fast but each connection = separate DB
└─ C: SQLAlchemy static pool with same connection
    └─ → More complex, overkill for SQLite
```

## Q5: Orchestrator DB strategy?

```
Q: How to manage DB engine in orchestrator?
├─ A: init_db → reuse same engine (chosen)
│   └─ → Single engine, safe for in-memory, consistent WAL mode
├─ B: New get_db() per insert
│   └─ → Simplistic but breaks in-memory + redundant engine creation
└─ C: Engine as singleton
    └─ → Cleanest but needs lifecycle management
```
