# 1-line: M8 — Application templates, CV selection, PrivacyError, HITL report. 15 tests, 124/124 full regression GREEN, 92% coverage.

## Changes

### Modified
- `src/prepare_application.py` — complete rewrite: template rendering, TF-IDF CV selection, `prepare_application()` orchestrator, `PrivacyError`
- `src/apply.py` — complete rewrite: `generate_report()` produces HITL markdown report

### Created
- `tests/test_prepare_application.py` — 15 tests covering all modules

### Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Template engine | Simple `{key}` replace | Python stdlib, no deps, explicit failure on missing keys |
| CV selection | TF-IDF cosine similarity | Reuses existing sklearn dependency |
| Privacy guard | `PrivacyError` exception | Explicit runtime check, testable, debuggable |
| Report format | Markdown string | Simple, viewable anywhere, no rendering deps |
| Output structure | `output/{board}/{offer_id}/` | Organized by source, easy to navigate |

## Test Results
- 15 new tests, all GREEN
- Full regression: 124/124 pass
- Coverage: prepare_application 91%, apply 95%, overall 92%
