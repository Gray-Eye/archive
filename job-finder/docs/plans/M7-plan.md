# M7 Plan: TF-IDF Scoring

## Overview

`score_offers()` in `src/classify_score.py` — TF-IDF cosine similarity between offer text and profile text. 7 tests, 100% coverage.

## API

```python
score_offers(db_path, profile_text) -> int
```

Computes TF-IDF vectors (english stop words) for all offers + profile, cosine similarity, updates `offers.tfidf_score` and `offers.score`.

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Algorithm | sklearn TfidfVectorizer + cosine_similarity | Standard, fast, already installed |
| Profile | Plain text string | Simple, extensible to user profile document |
| Normalization | score = tfidf_score (v1) | Direct mapping, can weight with FAISS later |
| Stop words | English | Standard for job postings |

## Dependencies

M5+M6 (offers rows with text) → M7 (scoring) → M8 (application)
