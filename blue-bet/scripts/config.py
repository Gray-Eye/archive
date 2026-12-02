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
