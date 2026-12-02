import pandas as pd
from scripts.config import DF_PLAYER_MINI, DF_COUNTRY
from scripts.utils.io import read_df, write_df


INPUT_PATH = DF_PLAYER_MINI
OUTPUT_PATH = DF_COUNTRY

print("Loading dataset...")
df_player_mini = read_df(INPUT_PATH)

df_player_mini = df_player_mini[
    df_player_mini["country_name"].notna() &
    (df_player_mini["country_name"] != "not found")
]

print(f"Processing data for {df_player_mini['country_name'].nunique()} unique countries...")

print("Calculating top N mean ratings...")
n_values = [1, 3, 5, 11, 23]
country_stats = []
grouped = df_player_mini.groupby("country_name")

for country, group in grouped:
    sorted_ratings = group["overall_rating"].dropna().sort_values(ascending=False)
    stats = {"country_name": country}
    for n in n_values:
        top_n = sorted_ratings.head(n)
        stats[f"ovr_{n}"] = top_n.mean()
    country_stats.append(stats)

df_country = pd.DataFrame(country_stats)

print("Calculating player counts by rating thresholds...")
thresholds = [70, 75, 80]
for limit in thresholds:
    above_limit = df_player_mini[df_player_mini["overall_rating"] > limit]
    counts_per_country = above_limit.groupby("country_name").size()
    df_country[f"players_above_{limit}"] = (
        df_country["country_name"]
        .map(counts_per_country)
        .fillna(0)
        .astype(int)
    )

print("\n--- Preview ---")
print(df_country.head())

write_df(df_country, OUTPUT_PATH)
print(f"\nSaved to {OUTPUT_PATH}")
