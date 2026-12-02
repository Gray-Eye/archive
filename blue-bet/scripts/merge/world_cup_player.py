import pandas as pd
from scripts.config import DATASETS_DIR, DF_COUNTRY, WC_PLAYER
from scripts.utils.io import read_df, write_df


WC_MINI_FE_PATH = DATASETS_DIR / "world_cup_mini_feature_engineer_cleaned_4.xlsx"
OUTPUT_PATH = WC_PLAYER

print("Loading datasets...")
df_wc_mini_fe = read_df(WC_MINI_FE_PATH)
df_country = read_df(DF_COUNTRY)

print("Merging Home features...")
df_merged = pd.merge(df_wc_mini_fe, df_country, how="left", left_on="Home", right_on="country_name")
df_merged = df_merged.drop(columns=["country_name"])

print("Merging Away features...")
df_merged = pd.merge(df_merged, df_country, how="left", left_on="Away", right_on="country_name", suffixes=('_home', '_away'))
df_merged = df_merged.drop(columns=["country_name"])

print("Identifying unmatched countries...")
map_na_home = df_merged[df_merged["players_above_70_home"].isna()]
map_na_away = df_merged[df_merged["players_above_70_away"].isna()]
home_unique = set(map_na_home["Home"].dropna().unique())
away_unique = set(map_na_away["Away"].dropna().unique())
wc_unique = home_unique | away_unique

print(f"Unmatched (Home): {len(home_unique)}, (Away): {len(away_unique)}, Total: {len(wc_unique)}")
if wc_unique:
    print("Sample unmatched:", list(wc_unique)[:10])

print("Filling missing values and saving...")
df_merged = df_merged.fillna(0)
write_df(df_merged, OUTPUT_PATH)
print(f"Saved to {OUTPUT_PATH}")
