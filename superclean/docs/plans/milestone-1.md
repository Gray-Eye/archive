# Milestone 1 — Pull & Rewrite Implementation Plan

**Objective:** Pull `credit_scoring` from GitHub, apply superclean cleaning patterns,
and rewrite every source file for 100% efficiency. 

## Steps

### 1. Clone the repo

```bash
git clone https://github.com/GuiRho/credit_scoring.git credit_scoring
```

Target directory: `superclean/credit_scoring/`.
On first run, the `.py` script handles this automatically.

### 2. Inventory the project

Walk the cloned tree and produce a manifest:

| File | Type | Lines | Purpose |
|------|------|-------|---------|
| ... | .py / .ipynb / .md | N | ... |

### 3. Apply generic cleaning rules

Every superclean pass applies these before any specialised cleaning:

- [ ] Normalise line endings (LF)
- [ ] Strip trailing whitespace
- [ ] Standardise indentation (4 spaces for Python)
- [ ] Remove unused imports
- [ ] Remove dead code / print statements
- [ ] Add/standardise module docstrings
- [ ] Extract inline constants to module-level or config

### 4. Rewrite .py files → v2/

For each `.py` file:

- [ ] Create `v2/<original_path>` mirror
- [ ] Rewrite logic for clarity and performance
- [ ] Add type hints
- [ ] Add minimal docstrings (purpose, args, returns)
- [ ] Break functions > 50 lines
- [ ] Add unit tests alongside in `v2/tests/`
- [ ] Verify: `pytest v2/tests/` passes

### 5. Clean notebooks

For each `.ipynb` file:

- [ ] Strip output cells
- [ ] Extract a `.py` script with all code cells in order
- [ ] Write a `README.md` documenting cell purpose, key variables, data sources
- [ ] Add a `requirements.txt` or `pyproject.toml` if missing

### 6. Promote v2

- [ ] Move originals into `v1/history/`
- [ ] Move `v2/` content to project root
- [ ] Run the full test suite
- [ ] Commit with message: `feat: pull and rewrite credit_scoring (M1)`

## Script design notes

The `.py` automation script should:

- Accept a GitHub URL as argument
- Clone into a configurable target dir
- Run each cleaning step as a composable function
- Log every action to stdout (and optionally a log file)
- Exit non-zero on any step failure

## Deliverables

- `scripts/pull-and-clean.py`
- `credit_scoring/v2/` — rewritten project
- `credit_scoring/v1/history/` — originals
- `credit_scoring/tests/` — unit tests
