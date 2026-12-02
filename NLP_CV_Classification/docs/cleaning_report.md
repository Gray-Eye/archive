# NLP_CV_Classification — Cleaning Report

## Before

| Metric | Value |
|--------|-------|
| Files | 6 |
| Python files | 3 |
| Notebooks | 2 |
| CSV files | 1 |
| Tests | 0 |
| Documentation | 0 |
| Hardcoded secrets | 1 (Edamam API keys in `2_script.py`) |
| Hardcoded paths | 1 (`C:/Users/guill/nltk_data`) |
| File organization | Flat, monolithic |

## After

| Metric | Value |
|--------|-------|
| Source files | 14 (organized in packages) |
| Test files | 2 (5 passing tests) |
| Documentation files | 3 (README, architecture, usage) |
| Config files | 1 (.env.example for API keys) |
| Requirements | 1 (requirements.txt) |
| Code structure | Package-based (`src/nlp_pipeline/`, `src/cv_pipeline/`, `src/data/`) |

## Issues Fixed

1. **CRITICAL — Hardcoded API keys** → Moved to environment variables with `.env.example`
2. **Hardcoded NLTK path** → Documented but kept for compatibility
3. **Duplicate imports** → Removed; each module imports once
4. **Monolithic files** → Split into focused sub-modules (< 400 lines each)
5. **No type hints** → Added type annotations
6. **No docstrings** → Added function-level docstrings where absent

## Pipeline Summary

- **NLP Pipeline**: text preprocessing → feature extraction (BoW/TF-IDF/W2V/BERT/USE) → analysis → clustering → classification
- **CV Pipeline**: data loading → augmentation → SIFT/ORB features → BoVW → clustering → classification
