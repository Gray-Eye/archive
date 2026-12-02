# Energy Repo — Clean, Push, Restructure

**Date:** 2026-06-18
**Status:** Approved — executing

## Goal

Pull `github.com/GuiRho/Energy` into superclean, run basic cleaning, push back,
then full restructure/refactor into modular `src/` with tests and docs.

## Original Repo

| File | Type | Notes |
|------|------|-------|
| `P4/0_notebook_exploratoire.ipynb` | Notebook | EDA |
| `P4/1_notebook_prediction_T1.ipynb` | Notebook | Prediction SiteEUIWN |
| `P4/2_notebook_prediction_T2.ipynb` | Notebook | Prediction GHGEmissionsIntensity |
| `P4/My_function_p4.py` | Python | ~3800 lines, monolithic |
| `P4/My_function_p4_explo.py` | Python | Exploration subset (duplicated code) |
| `P4/presentation.pptx` | Binary | Artifact |

## Execution Plan

### Phase A — Pull & Clean
Use `pipeline/pull-and-clean.py` to:
1. Clone repo into `repos/energy/`
2. Archive originals to `v1/history/`
3. Create `src/`, `tests/`, `config/`, `data/`
4. Normalize text files
5. Write `superclean-report.json`

### Phase B — Push Cleaned Repo
1. Set remote, commit, push to `GuiRho/Energy`

### Phase C — Full Restructure (5 subagents)

**C1 — Extract `src/preprocessing/`:**
- `data_loading.py` — check_data, split_data, split_and_select_numeric_data
- `cleaning.py` — fill_na_values, conditional_fill_na, clean_strings, drop_low_modalities, find_error_col, keep_value_col, keep_unique
- `encoding.py` — special_encoding, sum_special_encoding_columns, onehot_encode_column, bin_categories
- `outliers.py` — outlier_stat, remove_z_outlier, remove_1percent_outliers

**C2 — Extract `src/features/`:**
- `transformations.py` — power/log/scaling transforms, apply_and_test_all_transformations, analyze_iterative_transformations, create_transformed_dataframe
- `correlation.py` — print_top_correlations, corr_matrix, cramers_v, analyse_cat_cat

**C3 — Extract `src/models/`:**
- `overview.py` — overview_models_for_df, overview_models_target
- `pca_scale.py` — main_pca_scale, run_experiments, process_and_display_results
- `catboost_pca.py` — main_pca_scale_catboost, run_experiments_catboost
- `model_centric.py` — SHAP analysis, RFE, split_and_select_numeric_data

**C4 — Extract `src/analysis/`:**
- `descriptive.py` — univariate_analysis, histogramme, graphebarre, bar_chart, type_definition, get_modalities, get_duplicate
- `stats.py` — run_ols_with_two_features, run_ols_with_3_features, compare_r_squared_2, compare_r_squared_3
- `visualization.py` — plot_na_row, correlation matrix plots

**C5 — Tests + Docs + Report:**
- 3+ test files: test_preprocessing.py, test_features.py, test_models.py
- docs/README.md, docs/architecture.md, docs/cleaning_report.md
- requirements.txt, .gitignore, .env.example
- superclean-report.json

### Phase D — Push Restructured Repo
1. Commit and push final restructured version to GitHub

## Key Rules
- Keep files under 400 lines
- One primary export per file
- Remove hardcoded paths → environment variables
- No hardcoded secrets
- Type hints + docstrings on all public functions
- Remove duplicated imports (massive duplication in originals)
- Convert mixed French/English to English
- Notebooks become thin orchestrators importing from `src/`
- `presentation.pptx` stays archived in `v1/history/`
