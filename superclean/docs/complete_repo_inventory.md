# Complete Repo Inventory

Every repository pulled into superclean, its status, and what was produced.

## Repos

| Repo | Status | Purpose | Key Outputs |
|------|--------|---------|-------------|
| [credit_scoring](https://github.com/GuiRho/credit_scoring) | Cleaned ✓ | Credit scoring ML pipeline — data ingestion, feature engineering, model building, tuning, SHAP analysis, FastAPI serving, Streamlit dashboard | 14 source files (`src/credit_scoring/`), 6 test files (`tests/`), `pyproject.toml`, 39 MB model archived in `v1/history/` |

## credit_scoring — Details

**Pull date:** 2026-06-16
**Original structure:** ~20 flat `.py` scripts, hardcoded Windows paths (`C:/Users/gui/Documents/...`), 3 duplicate serving variants, 3 duplicate dashboard variants, 2 duplicate SHAP analysis variants, 39 MB `model.pkl` in git, broken `.gitignore`

**v2 structure:**
```
credit_scoring/
├── src/credit_scoring/
│   ├── ingest.py        # Data ingestion
│   ├── preprocess.py    # Cleaning & imputation
│   ├── features.py      # Feature engineering
│   ├── balance.py       # Balancing strategies
│   ├── algo_choice.py   # Algorithm comparison
│   ├── tuning.py        # Hyperparameter tuning
│   ├── analysis.py      # SHAP analysis
│   ├── plots.py         # SHAP visualizations
│   ├── drift.py         # Data drift monitoring
│   ├── serving.py       # FastAPI API
│   ├── dashboard.py     # Streamlit dashboard
│   ├── models.py        # Model loading utilities
│   └── config.py        # Unified config
├── tests/               # 6 test files
├── pyproject.toml       # Package config
└── v1/history/          # Original files (archive)
```

**Cleaning actions:**
- Removed all hardcoded absolute paths → configurable parameters
- Consolidated 3 serving files → 1, 3 dashboards → 1, 2 analysis → 1 + plots
- Added type hints + docstrings to all functions
- Created test suite (3 new test files)
- Removed 39 MB model.pkl from git tracking
- Fixed `.gitignore` (broken parquet+gcp line)
- Created installable package with `pyproject.toml`

## Dependency Map

Currently a single repo. Future pulls will be listed here with cross-references.
