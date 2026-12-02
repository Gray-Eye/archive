# 1-line: M6 — extract_offers() in processing.py, 7 tests, 109/109 full regression GREEN, 90% coverage.

## Changes

### Created
- `tests/test_processing.py` — 7 tests (extract, update, skip, fail, fields, text pass-through)
- `docs/plans/M6-plan.md`

### Modified
- `src/processing.py` — complete rewrite: `extract_offers()` using `extract_job_posting()`, `_get_unprocessed_offers()` helper

### Decisions
- Detection: `offers.title IS NULL` — clean state, survives re-runs
- Failure: graceful skip on parse error (JobPosting() defaults → all NULL)
- Extraction uses same phi3 model as M3 (configurable via caller)

## Test Results
- 7 new tests, all GREEN
- Full regression: 109/109 pass
- Coverage: processing.py 100%
