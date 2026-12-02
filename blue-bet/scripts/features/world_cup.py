import pandas as pd
import time
from scripts.config import PROCESSED_DIR, DATASETS_DIR, CONTEXT_DIR
from scripts.utils.io import read_df, write_df


start = time.time()

INPUT_PATH = DATASETS_DIR / "world_cup_mini_feature_engineer.xlsx"
OUTPUT_DATA = WC_CLEANED = DATASETS_DIR / "world_cup_mini_feature_engineer_cleaned_4.xlsx"
OUTPUT_CONTEXT = CONTEXT_DIR / "world_cup_mini_fe_cleaned_4.md"

world_cup_mini = read_df(INPUT_PATH)

world_cup_mini['Home_Odd_Mean'] = pd.to_numeric(world_cup_mini['Home_Odd_Mean'], errors='coerce')
world_cup_mini['Draw_Odd_Mean'] = pd.to_numeric(world_cup_mini['Draw_Odd_Mean'], errors='coerce')
world_cup_mini['Away_Odd_Mean'] = pd.to_numeric(world_cup_mini['Away_Odd_Mean'], errors='coerce')

world_cup_mini['Is_Home_Win'] = world_cup_mini['Home_Goal'] > world_cup_mini['Away_Goal']
world_cup_mini['Is_Away_Win'] = world_cup_mini['Away_Goal'] > world_cup_mini['Home_Goal']
world_cup_mini['Is_Draw'] = world_cup_mini['Home_Goal'] == world_cup_mini['Away_Goal']
world_cup_mini['Total_Goals'] = world_cup_mini['Home_Goal'] + world_cup_mini['Away_Goal']
world_cup_mini['Is_Cleansheet_Home'] = (world_cup_mini['Away_Goal'] == 0)
world_cup_mini['Is_Cleansheet_Away'] = (world_cup_mini['Home_Goal'] == 0)

goal_diff = abs(world_cup_mini['Home_Goal'] - world_cup_mini['Away_Goal'])
world_cup_mini['Is_H2_Win'] = goal_diff >= 2
world_cup_mini['Is_H3_Win'] = goal_diff >= 3

world_cup_mini['Is_Home_Favorite'] = world_cup_mini['Home_Odd_Mean'] < world_cup_mini['Away_Odd_Mean']
world_cup_mini['Is_Away_Favorite'] = world_cup_mini['Away_Odd_Mean'] < world_cup_mini['Home_Odd_Mean']

world_cup_mini['Is_Favorite_Winner'] = (
    (world_cup_mini['Is_Home_Favorite'] & world_cup_mini['Is_Home_Win']) |
    (world_cup_mini['Is_Away_Favorite'] & world_cup_mini['Is_Away_Win'])
)
world_cup_mini['Is_Outsider_Winner'] = (
    (world_cup_mini['Is_Away_Favorite'] & world_cup_mini['Is_Home_Win']) |
    (world_cup_mini['Is_Home_Favorite'] & world_cup_mini['Is_Away_Win'])
)
world_cup_mini['Is_HomeFavorite_Winner'] = (world_cup_mini['Is_Home_Favorite'] & world_cup_mini['Is_Home_Win'])
world_cup_mini['Is_AwayFavorite_Winner'] = (world_cup_mini['Is_Away_Favorite'] & world_cup_mini['Is_Away_Win'])
world_cup_mini['Is_HomeFavorite_H2Winner'] = (world_cup_mini['Is_HomeFavorite_Winner'] & world_cup_mini['Is_H2_Win'])
world_cup_mini['Is_HomeFavorite_H3Winner'] = (world_cup_mini['Is_HomeFavorite_Winner'] & world_cup_mini['Is_H3_Win'])

world_cup_mini = world_cup_mini.sort_values('Date').reset_index(drop=True)


def get_team_match_count(team, date, df, is_home=None):
    if is_home is True:
        team_matches = df[(df['Date'] < date) & (df['Home'] == team)]
    elif is_home is False:
        team_matches = df[(df['Date'] < date) & (df['Away'] == team)]
    else:
        team_matches = df[(df['Date'] < date) & ((df['Home'] == team) | (df['Away'] == team))]
    return len(team_matches)


for window in [1, 3, 5]:
    world_cup_mini[f'MatchCount_Hometeam_Home_{window}'] = world_cup_mini.apply(
        lambda row: min(get_team_match_count(row['Home'], row['Date'], world_cup_mini, is_home=True), window), axis=1)
    world_cup_mini[f'MatchCount_Hometeam_Total_{window}'] = world_cup_mini.apply(
        lambda row: min(get_team_match_count(row['Home'], row['Date'], world_cup_mini, is_home=None), window), axis=1)
    world_cup_mini[f'MatchCount_Awayteam_Away_{window}'] = world_cup_mini.apply(
        lambda row: min(get_team_match_count(row['Away'], row['Date'], world_cup_mini, is_home=False), window), axis=1)
    world_cup_mini[f'MatchCount_Awayteam_Total_{window}'] = world_cup_mini.apply(
        lambda row: min(get_team_match_count(row['Away'], row['Date'], world_cup_mini, is_home=None), window), axis=1)


def get_team_points_last_n(team, date, df, n, is_home=None):
    if is_home is True:
        team_matches = df[(df['Date'] < date) & (df['Home'] == team)].tail(n)
    elif is_home is False:
        team_matches = df[(df['Date'] < date) & (df['Away'] == team)].tail(n)
    else:
        team_matches = df[(df['Date'] < date) & ((df['Home'] == team) | (df['Away'] == team))].tail(n)
    points = 0
    for _, m in team_matches.iterrows():
        if m['Home'] == team:
            if m['Home_Goal'] > m['Away_Goal']:
                points += 3
            elif m['Home_Goal'] == m['Away_Goal']:
                points += 1
        elif m['Away'] == team:
            if m['Away_Goal'] > m['Home_Goal']:
                points += 3
            elif m['Away_Goal'] == m['Home_Goal']:
                points += 1
    return points


def get_team_cleansheet(team, date, df, n, is_home=None):
    if is_home is True:
        team_matches = df[(df['Date'] < date) & (df['Home'] == team)].tail(n)
    elif is_home is False:
        team_matches = df[(df['Date'] < date) & (df['Away'] == team)].tail(n)
    else:
        team_matches = df[(df['Date'] < date) & ((df['Home'] == team) | (df['Away'] == team))].tail(n)
    cs = 0
    for _, m in team_matches.iterrows():
        if m['Home'] == team:
            if m['Away_Goal'] == 0:
                cs += 1
        elif m['Away'] == team:
            if m['Home_Goal'] == 0:
                cs += 1
    return cs


def get_team_goals(team, date, df, n, is_home=None, goal_type='for'):
    if is_home is True:
        team_matches = df[(df['Date'] < date) & (df['Home'] == team)].tail(n)
    elif is_home is False:
        team_matches = df[(df['Date'] < date) & (df['Away'] == team)].tail(n)
    else:
        team_matches = df[(df['Date'] < date) & ((df['Home'] == team) | (df['Away'] == team))].tail(n)
    goals = 0
    for _, m in team_matches.iterrows():
        if m['Home'] == team:
            if goal_type == 'for':
                goals += m['Home_Goal']
            else:
                goals += m['Away_Goal']
        elif m['Away'] == team:
            if goal_type == 'for':
                goals += m['Away_Goal']
            else:
                goals += m['Home_Goal']
    return goals


for window in [1, 3, 5]:
    world_cup_mini[f'lastresultH{window}_Home'] = world_cup_mini.apply(
        lambda row: get_team_points_last_n(row['Home'], row['Date'], world_cup_mini, window, is_home=True), axis=1)
    world_cup_mini[f'lastresultA{window}_Away'] = world_cup_mini.apply(
        lambda row: get_team_points_last_n(row['Away'], row['Date'], world_cup_mini, window, is_home=False), axis=1)
    world_cup_mini[f'lastresultH{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_points_last_n(row['Home'], row['Date'], world_cup_mini, window, is_home=None), axis=1)
    world_cup_mini[f'lastresultA{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_points_last_n(row['Away'], row['Date'], world_cup_mini, window, is_home=None), axis=1)

    world_cup_mini[f'lastCS_H{window}_Home'] = world_cup_mini.apply(
        lambda row: get_team_cleansheet(row['Home'], row['Date'], world_cup_mini, window, is_home=True), axis=1)
    world_cup_mini[f'lastCS_A{window}_Away'] = world_cup_mini.apply(
        lambda row: get_team_cleansheet(row['Away'], row['Date'], world_cup_mini, window, is_home=False), axis=1)
    world_cup_mini[f'lastCS_H{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_cleansheet(row['Home'], row['Date'], world_cup_mini, window, is_home=None), axis=1)
    world_cup_mini[f'lastCS_A{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_cleansheet(row['Away'], row['Date'], world_cup_mini, window, is_home=None), axis=1)

    world_cup_mini[f'lastgoalsfor_H{window}_Home'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Home'], row['Date'], world_cup_mini, window, is_home=True, goal_type='for'), axis=1)
    world_cup_mini[f'lastgoalsfor_A{window}_Away'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Away'], row['Date'], world_cup_mini, window, is_home=False, goal_type='for'), axis=1)
    world_cup_mini[f'lastgoalsfor_H{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Home'], row['Date'], world_cup_mini, window, is_home=None, goal_type='for'), axis=1)
    world_cup_mini[f'lastgoalsfor_A{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Away'], row['Date'], world_cup_mini, window, is_home=None, goal_type='for'), axis=1)

    world_cup_mini[f'lastgoalsagainst_H{window}_Home'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Home'], row['Date'], world_cup_mini, window, is_home=True, goal_type='against'), axis=1)
    world_cup_mini[f'lastgoalsagainst_A{window}_Away'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Away'], row['Date'], world_cup_mini, window, is_home=False, goal_type='against'), axis=1)
    world_cup_mini[f'lastgoalsagainst_H{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Home'], row['Date'], world_cup_mini, window, is_home=None, goal_type='against'), axis=1)
    world_cup_mini[f'lastgoalsagainst_A{window}_Total'] = world_cup_mini.apply(
        lambda row: get_team_goals(row['Away'], row['Date'], world_cup_mini, window, is_home=None, goal_type='against'), axis=1)

for window in [1, 3, 5]:
    world_cup_mini[f'Goal_difference_Hometeam_Home_{window}'] = (
        world_cup_mini[f'lastgoalsfor_H{window}_Home'] - world_cup_mini[f'lastgoalsagainst_H{window}_Home'])
    world_cup_mini[f'Goal_difference_Hometeam_Total_{window}'] = (
        world_cup_mini[f'lastgoalsfor_H{window}_Total'] - world_cup_mini[f'lastgoalsagainst_H{window}_Total'])
    world_cup_mini[f'Goal_difference_Awayteam_Away_{window}'] = (
        world_cup_mini[f'lastgoalsfor_A{window}_Away'] - world_cup_mini[f'lastgoalsagainst_A{window}_Away'])
    world_cup_mini[f'Goal_difference_Awayteam_Total_{window}'] = (
        world_cup_mini[f'lastgoalsfor_A{window}_Total'] - world_cup_mini[f'lastgoalsagainst_A{window}_Total'])

    world_cup_mini[f'Goal_difference_match_{window}_Total'] = (
        world_cup_mini[f'Goal_difference_Hometeam_Total_{window}'] - world_cup_mini[f'Goal_difference_Awayteam_Total_{window}'])
    world_cup_mini[f'Goal_difference_match_{window}_Specific'] = (
        world_cup_mini[f'Goal_difference_Hometeam_Home_{window}'] - world_cup_mini[f'Goal_difference_Awayteam_Away_{window}'])

    world_cup_mini[f'Goal_difference_match_{window}_Total_ratio'] = world_cup_mini.apply(
        lambda row: (row[f'Goal_difference_match_{window}_Total'] /
                     max(row[f'MatchCount_Hometeam_Total_{window}'], row[f'MatchCount_Awayteam_Total_{window}'], 1)), axis=1)
    world_cup_mini[f'Goal_difference_match_{window}_Specific_ratio'] = world_cup_mini.apply(
        lambda row: (row[f'Goal_difference_match_{window}_Specific'] /
                     max(row[f'MatchCount_Hometeam_Home_{window}'], row[f'MatchCount_Awayteam_Away_{window}'], 1)), axis=1)

for window in [1, 3, 5]:
    world_cup_mini[f'Is_Goal_difference_match_{window}_Total_ratio_fav'] = (
        world_cup_mini[f'Goal_difference_match_{window}_Total_ratio'] > 0)
    world_cup_mini[f'Is_Goal_difference_match_{window}_Specific_ratio_fav'] = (
        world_cup_mini[f'Goal_difference_match_{window}_Specific_ratio'] > 0)
    world_cup_mini[f'Is_Goal_difference_match_{window}_Total_ratio_Bigfav'] = (
        world_cup_mini[f'Goal_difference_match_{window}_Total_ratio'] > 0.9)
    world_cup_mini[f'Is_Goal_difference_match_{window}_Specific_ratio_Bigfav'] = (
        world_cup_mini[f'Goal_difference_match_{window}_Specific_ratio'] > 0.9)

fav_columns = world_cup_mini.filter(like='Is_').columns
world_cup_mini[fav_columns] = world_cup_mini[fav_columns].astype(int)

write_df(world_cup_mini, WC_CLEANED)

import io
buffer = io.StringIO()
world_cup_mini.info(buf=buffer)
OUTPUT_CONTEXT.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT_CONTEXT, "w", encoding="utf-8") as f:
    f.write(f"# World Cup Cleaned DataFrame Info\n\n```text\n{buffer.getvalue()}```\n")

end = time.time()
print(f"Saved to {WC_CLEANED}")
print(f"Context file to {OUTPUT_CONTEXT}")
print(f'Pipeline done in {end - start:.2f} seconds')
