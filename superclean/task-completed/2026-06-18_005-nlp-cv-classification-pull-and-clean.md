# 1-line: Pulled and cleaned GuiRho/NLP_CV_Classification — restructured into src/nlp_pipeline/ + src/cv_pipeline/ + src/data/, added tests, docs, and cleaned report.

## Task
Pull and full superclean pipeline for `GuiRho/NLP_CV_Classification`.

## Repo Info
- **URL**: https://github.com/GuiRho/NLP_CV_Classification
- **Target**: `repos/NLP_CV_Classification/`
- **Original files**: 6 (2 notebooks, 3 Python, 1 CSV)
- **Language**: Jupyter Notebook (99.4%) + Python (0.6%)

## Changes Made

### Pull & Archive
- Cloned repo into `repos/NLP_CV_Classification/`
- Archiv originals to `v1/history/`
- Created structure: `src/`, `tests/`, `config/`, `data/`

### Clean (Source Restructure)
- **`src/nlp_pipeline/`** — 5 modules from `functions_p6.py`:
  - `preprocessing.py` — text cleaning, tokenization, lemmatization
  - `features.py` — BoW, TF-IDF, Word2Vec, BERT, USE
  - `analysis.py` — DataFrame stats, t-SNE plots
  - `clustering.py` — KMeans metrics, evaluation
  - `classification.py` — model tuning, final evaluation
- **`src/cv_pipeline/`** — 5 modules from `project_functions.py`:
  - `data.py` — data loading, splitting
  - `augmentation.py` — Albumentations pipelines
  - `features.py` — SIFT/ORB, BoVW
  - `clustering.py` — KMeans/GMM evaluation
  - `classification.py` — model tuning (RF, SVC, XGBoost)
  - `visualization.py` — UMAP, t-SNE plots
- **`src/data/extract_products.py`** — from `2_script.py` (API keys → env vars)

### Security Fixes
- **CRITICAL**: Removed hardcoded Edamam API keys, replaced with environment variables
- Added `.env.example` with documentation

### Tests (5 passing, 10 skipped due to optional deps)
- `test_data_functions.py` — 5 tests for CV data functions + API extraction
- `test_preprocessing.py` — 10 tests for NLP text cleaning (skipped without nltk)

### Documentation
- `docs/README.md` — project overview, setup, usage
- `docs/architecture.md` — pipeline flow diagrams, dependency table
- `docs/usage.md` — full code examples for both pipelines
- `docs/cleaning_report.md` — before/after metrics

### Report
- `superclean-report.json` — initial pipeline report (normalized 3 files)
- `docs/cleaning_report.md` — full before/after comparison

## Files Changed
```
+ src/__init__.py
+ src/data/__init__.py
+ src/data/extract_products.py
+ src/nlp_pipeline/__init__.py
+ src/nlp_pipeline/preprocessing.py
+ src/nlp_pipeline/features.py
+ src/nlp_pipeline/analysis.py
+ src/nlp_pipeline/clustering.py
+ src/nlp_pipeline/classification.py
+ src/cv_pipeline/__init__.py
+ src/cv_pipeline/data.py
+ src/cv_pipeline/augmentation.py
+ src/cv_pipeline/features.py
+ src/cv_pipeline/clustering.py
+ src/cv_pipeline/classification.py
+ src/cv_pipeline/visualization.py
+ tests/conftest.py
+ tests/test_data_functions.py
+ tests/test_preprocessing.py
+ docs/README.md
+ docs/architecture.md
+ docs/usage.md
+ docs/cleaning_report.md
+ requirements.txt
+ .env.example
+ superclean-report.json
```

## Decisions
- Kept hardcoded NLTK path as-is (compatibility), documented it
- Skipped full nltk-dependent tests as they need NLTK data downloads
- Split monolithic files into focused sub-modules (< 400 lines each)
- Used lazy loading for BERT/USE models (load once, cache globally)

## Next Steps
- Install nltk data and run full test suite
- Run NLP pipeline end-to-end with actual product data
- Run CV pipeline with image dataset
