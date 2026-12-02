# Blue Bet

Football match analysis and prediction project. World Cup 2026 first, then leagues.

## Startup

```bash
source .venv/Scripts/activate   # Git Bash
.venv\Scripts\activate          # CMD
python scripts/features/world_cup.py  # run any script from project root
```

## Protocol

- Always read `docs/agent/Next_build.md` at session start.
- Work one task at a time until validated.
- Use `scripts/config.py` for all paths and constants (never hardcode paths).

## Pipeline order

**World Cup:** `scripts/features/world_cup.py` → `scripts/merge/world_cup_player.py` → `scripts/features/player.py`

**Player:** `scripts/clean/player.py` → `scripts/features/country.py` → `scripts/merge/player_value_perf.py`

## Data flow

- Source: `data/raw/` (never modify, read-only)
- Generated: `data/processed/datasets/` (always regenerable by scripts)
- Context files: `data/processed/context/` (dataframe .md summaries)

Key source files: `data/raw/world_cup/WorldCup2026.xlsx`, `data/raw/player/player_value_june_25.csv`

## Generating context (for yourself)

Use the `df_to_markdown()` helper in `scripts/utils/context_writer.py`:
```python
from scripts.utils.context_writer import df_to_markdown
from scripts.config import CONTEXT_DIR
df_to_markdown(df, "name", CONTEXT_DIR / "name.md")
```

## Dependencies

No `requirements.txt`. Install as needed: `pandas`, `openpyxl`, `matplotlib`, `seaborn`, `scikit-learn`, `rapidfuzz`.

## Leakage columns (never in model features)

`Cleansheet_Home`, `Cleansheet_Away`, `Is_Home`, `Is_Away`, `Is_Draw`, `Is_H2_Win`, `Home_Goal`, `Away_Goal`

## Domain rules (from `docs/knowledge.md`)

- Favorite = lowest odd; Outsider = highest odd
- Compare `Home_Odd_Mean` / `Away_Odd_Mean`
- Position codes: `Att_3, Mid_3, Def_4, G_1`; `cb:def, cm:mid, rw:att`

## Current task

`docs/agent/Next_build.md` Task 1: create `scripts/merge/country_mapping.py` to join `world_cup_mini_feature_engineer_cleaned_4.xlsx` with `df_country.xlsx` via `iso3.csv`.

## Future

Runners: maintain codebase, dashboards, and entire project autonomously & accessibly.
