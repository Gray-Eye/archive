# Milestone 2 — Core Analysis Scripts Implementation Plan

**Objective:** Build the reusable analysis pipeline that evolves superclean into
an omni autonomous analyst.

## Analysis modules

### 2.1 Context extraction

`src/extract_context.py`

Parse imports, schemas, docstrings, and structural info from code and notebooks:

```python
def extract_imports(path: str | Path) -> list[dict]
def extract_schema(path: str | Path) -> dict  # .info() for DataFrames
def extract_docstrings(path: str | Path) -> list[dict]
def extract_notebook_structure(path: str | Path) -> dict
```

### 2.2 Code metrics

`src/metrics.py`

Compute quantitative measures of code quality and complexity:

- SLOC (physical, logical)
- Cyclomatic complexity per function
- Import dependency count and graph
- Notebook cell count, code vs markdown ratio
- Function length distribution

### 2.3 Data cleaning utilities

`src/data_cleaning.py`

Detect and fix common data quality issues:

- Missing values (count, ratio, pattern)
- Type mismatches
- Outlier detection (IQR, z-score)
- Inconsistent naming (column names, categorical values)
- Duplicate row detection

### 2.4 Analysis & reporting

`src/report.py`

Generate structured markdown reports:

```markdown
# Analysis Report: [project name]

## Summary

| Metric | Value |
|--------|-------|
| Files | N |
| Total SLOC | N |
| Functions | N |
| Notebook cells | N |

## Code Quality

...

## Data Quality

...

## Recommendations

...
```

## File layout

```
src/
├── extract_context.py   # 2.1
├── metrics.py           # 2.2
├── data_cleaning.py     # 2.3
├── report.py            # 2.4
└── __init__.py
tests/
├── test_extract_context.py
├── test_metrics.py
├── test_data_cleaning.py
└── test_report.py
```

## Verification

- `pytest tests/` — all unit tests pass
- Each module < 400 lines
- Run against `credit_scoring` (from M1) as a real-world smoke test
