# M6 Plan: Structured Extraction

## Overview

`extract_offers()` in `src/processing.py` — uses LLM extractor to pull structured fields from raw_offers.raw_text into offers table. 7 tests, 100% coverage.

## API

```python
extract_offers(db_path, client, model="phi3") -> int
```

Finds offers rows where `title IS NULL` and `raw_text IS NOT NULL`, calls `extract_job_posting()` for each, updates: title, company, location, salary_min/max, skills, seniority, employment_type.

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Detection | offers.title IS NULL | Clean state check, survives re-runs |
| Extractor | extract_job_posting (existing) | Reuses M3 component, consistent parsing |
| Failure handling | Graceful skip on parse error | JobPosting() defaults → all NULL |
| Text source | raw_offers.raw_text | Already cleaned in M4 |

## Dependencies

M5 (offers rows) → M6 (extraction) → M7 (scoring)
