import numpy as np
import pandas as pd
from scripts.config import DATASETS_DIR
from scripts.utils.io import read_df, write_df


WC_PATH = DATASETS_DIR / "world_cup_player.xlsx"
WC_FE_PATH = DATASETS_DIR / "world_cup_player_FE.xlsx"

df_wcp = read_df(WC_PATH)


def calculate_opportunity_score_filtered(df, odd_col, diff_col):
    filtered_mask = (
        (df[odd_col] >= 1) & (df[odd_col] <= 10)
        & (df[diff_col] >= -15) & (df[diff_col] <= 15)
    )
    training_data = df[filtered_mask][[odd_col, diff_col]].dropna()
    if len(training_data) < 2:
        m, c = 0, 0
    else:
        m, c = np.polyfit(training_data[odd_col], training_data[diff_col], 1)
    y_f = m * df[odd_col] + c
    x_f = (df[diff_col] - c) / m
    delta_y = df[diff_col] - y_f
    delta_x = df[odd_col] - x_f
    is_above = df[diff_col] > y_f
    return np.where(is_above, np.sqrt(delta_x**2 + delta_y**2), 0.0)


df_wcp["d_ovr_11_home"] = df_wcp["ovr_11_home"] - df_wcp["ovr_11_away"]
df_wcp["d_ovr_11_away"] = df_wcp["ovr_11_away"] - df_wcp["ovr_11_home"]
df_wcp["d_ovr_23_home"] = df_wcp["ovr_23_home"] - df_wcp["ovr_23_away"]
df_wcp["d_ovr_23_away"] = df_wcp["ovr_23_away"] - df_wcp["ovr_23_home"]

df_wcp["Is_ovr_11_home"] = (df_wcp["d_ovr_11_home"] > 2).astype(int)
df_wcp["Is_ovr_11_away"] = (df_wcp["d_ovr_11_away"] > 2).astype(int)
df_wcp["Is_ovr_11_similar"] = (df_wcp["d_ovr_11_home"].abs() <= 2).astype(int)
df_wcp["Is_ovr_11_big_home"] = (df_wcp["d_ovr_11_home"] > 5).astype(int)
df_wcp["Is_ovr_11_big_away"] = (df_wcp["d_ovr_11_away"] > 5).astype(int)
df_wcp["Is_ovr_11_verybig_home"] = (df_wcp["d_ovr_11_home"] > 10).astype(int)
df_wcp["Is_ovr_11_verybig_away"] = (df_wcp["d_ovr_11_away"] > 10).astype(int)
df_wcp["Is_ovr_23_home"] = (df_wcp["d_ovr_23_home"] > 0).astype(int)
df_wcp["Is_ovr_23_away"] = (df_wcp["d_ovr_23_away"] > 0).astype(int)

df_wcp["Is_ovr_11_home_winner"] = (
    (df_wcp["Is_ovr_11_home"] == 1) & (df_wcp["Is_Home_Win"] == 1)).astype(int)
df_wcp["Is_ovr_11_away_winner"] = (
    (df_wcp["Is_ovr_11_away"] == 1) & (df_wcp["Is_Away_Win"] == 1)).astype(int)
df_wcp["Is_ovr_11_sim_draw"] = (
    (df_wcp["Is_ovr_11_similar"] == 1) & (df_wcp["Is_Draw"] == 1)).astype(int)
df_wcp["Is_ovr_11_big_home_winner"] = (
    (df_wcp["Is_ovr_11_big_home"] == 1) & (df_wcp["Is_Home_Win"] == 1)).astype(int)
df_wcp["Is_ovr_11_big_away_winner"] = (
    (df_wcp["Is_ovr_11_big_away"] == 1) & (df_wcp["Is_Away_Win"] == 1)).astype(int)
df_wcp["Is_ovr_11_verybig_home_winner"] = (
    (df_wcp["Is_ovr_11_verybig_home"] == 1) & (df_wcp["Is_Home_Win"] == 1)).astype(int)
df_wcp["Is_ovr_11_verybig_away_winner"] = (
    (df_wcp["Is_ovr_11_verybig_away"] == 1) & (df_wcp["Is_Away_Win"] == 1)).astype(int)

df_wcp["OosH"] = calculate_opportunity_score_filtered(df_wcp, "Home_Odd_Mean", "d_ovr_11_home")
df_wcp["OosA"] = calculate_opportunity_score_filtered(df_wcp, "Away_Odd_Mean", "d_ovr_11_away")

write_df(df_wcp, WC_FE_PATH)
print(f"Saved to {WC_FE_PATH}")
