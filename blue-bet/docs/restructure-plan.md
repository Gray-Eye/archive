# Blue Bet Restructure Plan

## Goal
Reproject the codebase for AI-smart navigation: minimal nesting, signal-rich naming, central config, clear raw/processed separation.

---

## Phase 1: Infrastructure

1. Create `scripts/__init__.py` (empty)
2. Create sub-packages: `scripts/clean/`, `scripts/features/`, `scripts/merge/`, `scripts/utils/` — each with `__init__.py`
3. Create `scripts/config.py` with `ROOT_DIR`, `RAW_DIR`, `PROCESSED_DIR`, `CONTEXT_DIR`, source/output paths, `LEAKAGE_COLS`
4. Create `scripts/utils/io.py` — central `read_df()` / `write_df()` using config paths
5. Create `scripts/utils/context_writer.py` — `df_to_markdown(df, name)` replacing io.StringIO boilerplate
6. Create `data/raw/` subdirs: `world_cup/`, `player/`, `team/`, `match/`
7. Create `data/processed/` subdirs: `datasets/`, `context/`
8. Create `notebooks/`

## Phase 2: Move data files

| Source | Destination |
|---|---|
| `data/World Cup/` source files | `data/raw/world_cup/` |
| `data/Player/` source files | `data/raw/player/` |
| `data/Team/` source files | `data/raw/team/` |
| `data/Match/` source files | `data/raw/match/` |
| `data/Datasets/*.xlsx` | `data/processed/datasets/` |
| `data/World Cup/*_cleaned*.xlsx` (derived) | `data/processed/datasets/` |
| `docs/dataframe/*` (.md) | `data/processed/context/` |
| `docs/ELO.txt` | `data/raw/team/ELO.txt` |
| `docs/gouvernance/iso3.csv` | `data/raw/team/iso3.csv` |
| `df_wc_mini_fe_merged.md` (root → data/processed/context/) | Already moved to `docs/dataframe/world cup/` → to `data/processed/context/` |

Delete empty `data/Datasets/`, `data/World Cup/`, `data/Player/`, `data/Team/`, `data/Match/` after move.

## Phase 3: Move + rewrite scripts

Each script gets `from scripts.config import ...` and drops hardcoded `c:/Users/gui/...` paths.

| Script | New home | Notes |
|---|---|---|
| `data_context_loader.py` | `scripts/utils/context_writer.py` | Generalize to reusable function |
| `data_context_player.py` | Merge into `scripts/utils/context_writer.py` | Same, reuse |
| `clean_player.py` | `scripts/clean/player.py` | Use config paths |
| `create_df_country.py` | `scripts/features/country.py` | Use config paths |
| `feature_engineering_worldcup.py` | `scripts/features/world_cup.py` | Use config paths |
| `fe_world_cup_player.py` | `scripts/features/player.py` | Extract `calculate_opportunity_score` to `utils/` |
| `merge_player_value_perf.py` | `scripts/merge/player_value_perf.py` | Use config paths |
| `merge_world_cup_player.py` | `scripts/merge/world_cup_player.py` | Use config paths |
| `analysis.py` | `scripts/analysis.py` (keep at scripts root) | Viz script, standalone |
| `My_function_p4.py` + `My_function_p4_explo.py` | `scripts/utils/scoring.py` (merge) | Shared scoring functions |

Notebooks create nested path issues — keep in `script/exploration functions/` to avoid breaking relative imports, but rename to remove space: `script/exploration-functions/`.

Actually: move notebooks to `notebooks/` with numbered prefixes:
- `0_notebook_exploratoire.ipynb` → `notebooks/00_exploration.ipynb`
- `1_notebook_prediction_T1.ipynb` → `notebooks/01_prediction_T1.ipynb`
- `first_exploration.ipynb` → `notebooks/02_first_exploration.ipynb`
- `world_cup_main.ipynb` → `notebooks/03_world_cup_main.ipynb`

## Phase 4: Merge AGENT.md → AGENTS.md

Merge workflow/phases from `docs/agent/AGENT.md` into root `AGENTS.md`, then delete `docs/agent/AGENT.md`.

Move `notes.txt` → `docs/notes.md`.

## Phase 5: Config updates

- `opencode.jsonc`: `instructions` → `["AGENTS.md", "docs/knowledge.md", "docs/agent/Next_build.md"]`
- `.gitignore`: Add `data/processed/context/` (regenerable), remove stale dir ignores

---

## config.py content

```python
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
DATASETS_DIR = PROCESSED_DIR / "datasets"
CONTEXT_DIR = PROCESSED_DIR / "context"

# Source files
WC_SOURCE = RAW_DIR / "world_cup" / "WorldCup2026.xlsx"
PLAYER_SOURCE = RAW_DIR / "player" / "player_value_june_25.csv"

# Generated output paths
WC_CLEANED = DATASETS_DIR / "world_cup_mini_feature_engineer_cleaned_4.xlsx"
DF_COUNTRY = DATASETS_DIR / "df_country.xlsx"
WC_PLAYER = DATASETS_DIR / "world_cup_player.xlsx"
WC_PLAYER_FE = DATASETS_DIR / "world_cup_player_FE.xlsx"
DF_PLAYER_MINI = DATASETS_DIR / "df_player_mini.xlsx"
DF_PLAYER_STATS_TEST = DATASETS_DIR / "df_player_stats_test.xlsx"

# Leakage columns (never in model features, only as targets)
LEAKAGE_COLS = [
    "Cleansheet_Home", "Cleansheet_Away",
    "Is_Home", "Is_Away", "Is_Draw", "Is_H2_Win",
    "Home_Goal", "Away_Goal",
]
```

## io.py content

```python
from pathlib import Path
import pandas as pd

def read_df(path: Path) -> pd.DataFrame:
    ext = path.suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    elif ext in (".xlsx", ".xls"):
        return pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported format: {ext}")

def write_df(df: pd.DataFrame, path: Path, index: bool = False):
    ext = path.suffix.lower()
    path.parent.mkdir(parents=True, exist_ok=True)
    if ext == ".csv":
        df.to_csv(path, index=index)
    elif ext in (".xlsx", ".xls"):
        df.to_excel(path, index=index)
    else:
        raise ValueError(f"Unsupported format: {ext}")
```

## context_writer.py content

```python
import io
import pandas as pd
from pathlib import Path

def df_to_markdown(df: pd.DataFrame, name: str, path: Path):
    buffer = io.StringIO()
    df.info(buf=buffer)
    info_string = buffer.getvalue()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {name} Info\n\n```text\n{info_string}\n```\n")
```
