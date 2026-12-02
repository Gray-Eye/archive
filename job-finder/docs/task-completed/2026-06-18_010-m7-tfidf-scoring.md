# 1-line: M7 — score_offers() in classify_score.py, TF-IDF cosine similarity, 7 tests, 109/109 full regression GREEN, 90% coverage.

## Changes

### Created
- `tests/test_classify_score.py` — 7 tests (count, score, ranking, empty, profile, single, null text)
- `docs/plans/M7-plan.md`

### Modified
- `src/classify_score.py` — complete rewrite: `score_offers()` using sklearn TfidfVectorizer, updates tfidf_score + score

### Decisions
- Algorithm: sklearn TfidfVectorizer (english stop words) + cosine_similarity
- Profile: plain text string (v1, extensible to user doc)
- Normalization: score = tfidf_score (v1, can weight with FAISS distance later)

## Test Results
- 7 new tests, all GREEN
- Full regression: 109/109 pass
- Coverage: classify_score.py 100%, overall 90%
