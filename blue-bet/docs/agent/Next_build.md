# Next builds 

Always work on 1 task at a time. Stay on the task until it's clearly validated.

## ✅ Ponytail rewrite complete
9 files, 1,290 LOC (86% reduction from 8,921). `model_evaluation.py` split from 7,048→354 LOC (5 files).
Pipeline scripts (1,873→936 LOC) merged into 4 files. Output: `Active/ponytails/Blue Bet/ponytail/`
Note: Ponytail scripts use `blue_bet.py` CLI, not `scripts/`. Tasks below target original `scripts/` path.

TASK 0
0) AGENT.md file
The Folder structure chapter need to be completed.

Replace with a schema, only from this content.
"
Level 0
Blue Bet : Main project folder

Level 1
Blue Bet > dashboard : dashboards in pbix and dataframe designed for viz 
Blue Bet > data : source & modified files at multiple granularity (player, team, match, perf, results)
Blue Bet > docs : project, agent, dataframe and script documentation in markdown files 
Blue Bet > script : python scripts (I/O, explore, create context, clean, feature engineer, etc.)
"

Therefore, Don't read every file of the codebase. 
Just the folder structure to verify the above content, not the file content.

-----


TASK 1
1) create data_mapping_merge.py

File 1 : /data/Datasets/world_cup_mini_feature_engineer_cleaned_4.xlsx
File 2 :  /data/Datasets/df_country.xlsx
File 3 : /docs/gouvernance/iso3.csv


1 - Add the country code in df_wc_mini_fe

Find the best corresponding values between 2 country names columns :
- 'Home' and 'Away' columns in df_wc_mini_fe
- 'name' column in country_code

Give the values of 'Home' and 'Away' without any match found in 'name'
Pick value from iso3 column in country_code and create 2 new columns : Home_code and Away_code in df_wc_mini_fe


2 - Add the country code in df_country

Find the best corresponding values between 2 country names columns :
- 'Home' and 'Away' columns in df_wc_mini_fe
- 'country_name' column in df_country

Pick value from iso3 column in country_code and create a new column : Country_code in df_country


3 - Create new features in df_wc_mini_fe based on df_country informations

In df_wc_ take home and away columns to look in df_country for their corresponding row based on 'country_code'. 
Create new columns in df_wc_ from df_country. New columns will be named Home_{colname_in_df_country} Away_{colname_in_df_country}.
Example : Home_Ovr_11.