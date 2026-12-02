import numpy as np
import pandas as pd
import time
from rapidfuzz import fuzz
from scripts.config import RAW_DIR, DF_PLAYER_MINI, DF_PLAYER_STATS_TEST
from scripts.utils.io import read_df, write_df


start = time.time()

OUTPUT_PATH = DF_PLAYER_STATS_TEST
PLAYER_STATS_PATH = RAW_DIR / "player" / "players_data_perf_light_25_26.csv"

df_player_stats = pd.read_csv(PLAYER_STATS_PATH)
df_player_mini = read_df(DF_PLAYER_MINI)

df_player_mini["merge_column"] = df_player_mini["player_name_clean"] + " " + df_player_mini["club_name"]
df_player_stats["merge_column"] = df_player_stats["Player"] + " " + df_player_stats["Squad"]

stats_keys = df_player_stats["merge_column"].dropna().unique()
stats_keys_set = set(stats_keys)


def get_token_sort_match(key, choices_set, choices_list, threshold=70):
    if pd.isna(key):
        return None
    if key in choices_set:
        return key
    best_choice, best_score = None, 0
    for choice in choices_list:
        score = fuzz.token_sort_ratio(key, choice)
        if score > best_score and score >= threshold:
            best_score = score
            best_choice = choice
    return best_choice


df_player_mini["temp_stats_key_match"] = df_player_mini["merge_column"].apply(
    lambda x: get_token_sort_match(x, stats_keys_set, stats_keys, threshold=70))

df_player_stats_test = pd.merge(
    df_player_mini,
    df_player_stats[["merge_column", "Player", "Min", "Gls", "Ast", "CrdY", "CrdR", "Sh", "SoT", "SoT%"]],
    how="left", left_on="temp_stats_key_match", right_on="merge_column", suffixes=("", "_stats"))

df_player_stats_test = df_player_stats_test.drop(columns=["temp_stats_key_match", "merge_column_stats"])

write_df(df_player_stats_test, OUTPUT_PATH)
print(f"Saved to {OUTPUT_PATH}")

end = time.time()
print(f'Pipeline done in {end - start:.2f} seconds')
