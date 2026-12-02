import pandas as pd
import re
from scripts.config import PLAYER_SOURCE, DF_PLAYER_MINI
from scripts.utils.io import write_df


INPUT_PATH = PLAYER_SOURCE
OUTPUT_PATH = DF_PLAYER_MINI

print("Loading dataset...")
df_player_value = pd.read_csv(INPUT_PATH)

print("Cleaning player names...")
df_player_value["player_name_clean"] = (
    df_player_value["description"]
    .str.extract(r"^([^(\(]+)", expand=False)
    .str.strip()
)

print("Extracting nationalities...")
pattern_1_2 = r"(?:\) is a|\) is an)\s+([A-Za-zÀ-ÿ\s'-]+?)\s+(?:association\s+|professional\s+)?(?:footballer|soccer)"
pattern_3 = r"is a footballer from\s+([A-Za-zÀ-ÿ\s'-]+?)\s*\(?"

df_player_value["nationality"] = df_player_value["description"].str.extract(pattern_1_2, expand=False)
mask = df_player_value["nationality"].isna()
df_player_value.loc[mask, "nationality"] = df_player_value.loc[mask, "description"].str.extract(pattern_3, expand=False)
df_player_value["nationality"] = df_player_value["nationality"].str.strip().fillna("not found")

print("Mapping nationalities to country names...")
nationality_to_country = {
    "Albanian": "Albania", "Algerian": "Algeria", "American": "United States",
    "Andorran": "Andorra", "Angolan": "Angola", "Argentine": "Argentina",
    "Armenian": "Armenia", "Australian": "Australia", "Austrian": "Austria",
    "Azerbaijani": "Azerbaijan", "Belarusian": "Belarus", "Belgian": "Belgium",
    "Beninese": "Benin", "Bolivian": "Bolivia", "Bosnia and Herzegovina": "Bosnia & Herzegovina",
    "Brazilian": "Brazil", "British": "England", "Bulgarian": "Bulgaria",
    "Bissau-Guinean": "Guinea Bissau", "Burkinabé": "Burkina Faso",
    "Cameroonian": "Cameroon", "Canadian": "Canada", "Cape Verdean": "Cape Verde",
    "Chilean": "Chile", "Chinese": "China", "Colombian": "Colombia",
    "Costa Rican": "Costa Rica", "Croatian": "Croatia", "Cypriot": "Cyprus",
    "Czech": "Czech Republic", "Danish": "Denmark", "Dutch": "Netherlands",
    "Ecuadorian": "Ecuador", "Egyptian": "Egypt", "Emirati": "United Arab Emirates",
    "English": "England", "Estonian": "Estonia", "Finnish": "Finland",
    "French": "France", "G": "Georgia", "Gabonese": "Gabon", "Gambian": "Gambia",
    "German": "Germany", "Ghanaian": "Ghana", "Greek": "Greece",
    "Guinean": "Guinea", "Haitian": "Haiti", "Honduran": "Honduras",
    "Hungarian": "Hungary", "Icelandic": "Iceland", "Indian": "India",
    "Indonesian": "Indonesia", "Iranian": "Iran", "Iraqi": "Iraq",
    "Irish": "Ireland", "Israeli": "Israel", "Italian": "Italy",
    "Ivorian": "Ivory Coast", "Jamaican": "Jamaica", "Japanese": "Japan",
    "Jordanian": "Jordan", "Kazakhstani": "Kazakhstan", "Kenyan": "Kenya",
    "Korean": "South Korea", "Kosovan": "Kosovo", "Kuwaiti": "Kuwait",
    "Latvian": "Latvia", "Lebanese": "Lebanon", "Liberian": "Liberia",
    "Libyan": "Libya", "Lithuanian": "Lithuania", "Luxembourgian": "Luxembourg",
    "Macedonian": "North Macedonia", "Malagasy": "Madagascar", "Malawian": "Malawi",
    "Malian": "Mali", "Maltese": "Malta", "Mauritanian": "Mauritania",
    "Mexican": "Mexico", "Moldovan": "Moldova", "Montenegrin": "Montenegro",
    "Moroccan": "Morocco", "Mozambican": "Mozambique", "Nambian": "Namibia",
    "New Zealander": "New Zealand", "Nigerian": "Nigeria", "Nigerien": "Niger",
    "Northern Irish": "Northern Ireland", "Norwegian": "Norway",
    "Pakistani": "Pakistan", "Palestinian": "Palestine", "Panamanian": "Panama",
    "Paraguayan": "Paraguay", "Peruvian": "Peru", "Polish": "Poland",
    "Portuguese": "Portugal", "Puerto Rican": "Puerto Rico", "Qatari": "Qatar",
    "Romanian": "Romania", "Russian": "Russia", "Rwandan": "Rwanda",
    "Salvadoran": "Salvador", "Saudi Arabian": "Saudi Arabia",
    "Scottish": "Scotland", "Senegalese": "Senegal", "Serbian": "Serbia",
    "Sierra Leonean": "Sierra Leone", "Slovak": "Slovakia", "Slovenian": "Slovenia",
    "South African": "South Africa", "Spanish": "Spain", "Sudanese": "Sudan",
    "Surinamese": "Suriname", "Swedish": "Sweden", "Swiss": "Switzerland",
    "Syrian": "Syria", "Tajikistani": "Tajikistan", "Tanzanian": "Tanzania",
    "Togolese": "Togo", "Trinidad and Tobago": "Trinidad & Tobago",
    "Tunisian": "Tunisia", "Turkish": "Turkey", "Turkmen": "Turkmenistan",
    "Ugandan": "Uganda", "Ukranian": "Ukraine", "Uruguayan": "Uruguay",
    "Uzbekistani": "Uzbekistan", "Venezuelan": "Venezuela", "Vietnamese": "Vietnam",
    "Welsh": "Wales", "Zambian": "Zambia", "Zimbabwean": "Zimbabwe",
    "not found": "not found"
}

df_player_value["country_name"] = df_player_value["nationality"].map(nationality_to_country)

country_to_flag = {
    "Albania": "al", "Algeria": "dz", "Argentina": "ar", "Australia": "au",
    "Austria": "at", "Belgium": "be", "Bolivia": "bo", "Bosnia & Herzegovina": "ba",
    "Brazil": "br", "Bulgaria": "bg", "Cameroon": "cm", "Canada": "ca",
    "Chile": "cl", "China": "cn", "Colombia": "co", "Costa Rica": "cr",
    "Croatia": "hr", "Czech Republic": "cz", "Denmark": "dk", "Ecuador": "ec",
    "Egypt": "eg", "England": "gb-eng", "Estonia": "ee", "Finland": "fi",
    "France": "fr", "Gabon": "ga", "Gambia": "gm", "Georgia": "ge",
    "Germany": "de", "Ghana": "gh", "Greece": "gr", "Guinea": "gn",
    "Honduras": "hn", "Hungary": "hu", "Iceland": "is", "India": "in",
    "Indonesia": "id", "Iran": "ir", "Iraq": "iq", "Ireland": "ie",
    "Israel": "il", "Italy": "it", "Ivory Coast": "ci", "Jamaica": "jm",
    "Japan": "jp", "Jordan": "jo", "Kazakhstan": "kz", "Kenya": "ke",
    "Kosovo": "xk", "Latvia": "lv", "Lebanon": "lb", "Liberia": "lr",
    "Libya": "ly", "Lithuania": "lt", "Luxembourg": "lu", "Madagascar": "mg",
    "Malawi": "mw", "Mali": "ml", "Malta": "mt", "Mauritania": "mr",
    "Mexico": "mx", "Moldova": "md", "Montenegro": "me", "Morocco": "ma",
    "Mozambique": "mz", "Namibia": "na", "Netherlands": "nl", "New Zealand": "nz",
    "Niger": "ne", "Nigeria": "ng", "North Macedonia": "mk", "Northern Ireland": "gb-nir",
    "Norway": "no", "Pakistan": "pk", "Palestine": "ps", "Panama": "pa",
    "Paraguay": "py", "Peru": "pe", "Poland": "pl", "Portugal": "pt",
    "Qatar": "qa", "Romania": "ro", "Russia": "ru", "Saudi Arabia": "sa",
    "Scotland": "gb-sct", "Senegal": "sn", "Serbia": "rs", "Slovakia": "sk",
    "Slovenia": "si", "South Africa": "za", "South Korea": "kr", "Spain": "es",
    "Sudan": "sd", "Suriname": "sr", "Sweden": "se", "Switzerland": "ch",
    "Syria": "sy", "Tajikistan": "tj", "Tanzania": "tz", "Togo": "tg",
    "Tunisia": "tn", "Turkey": "tr", "Uganda": "ug", "Ukraine": "ua",
    "United Arab Emirates": "ae", "United States": "us", "Uruguay": "uy",
    "Uzbekistan": "uz", "Venezuela": "ve", "Vietnam": "vn", "Wales": "gb-wls",
    "Zambia": "zm", "Zimbabwe": "zw",
}

df_player_value["country_code"] = df_player_value["country_name"].map(lambda x: country_to_flag.get(x, x))

print("Calculating age and growth metrics...")
df_player_value["dob"] = pd.to_datetime(df_player_value["dob"], errors='coerce')
player_date = pd.to_datetime("2025-06-30")
df_player_value["age"] = ((player_date - df_player_value["dob"]).dt.days / 365.25).apply(
    lambda x: int(x) if pd.notnull(x) else None
)
df_player_value["grow"] = df_player_value["potential"] - df_player_value["overall_rating"]

print("Finalizing and saving dataset...")
col_mini = [
    'player_name_clean', 'overall_rating', 'positions', 'age', 'potential',
    'club_name', 'country_name', 'player_id', 'dob', 'value', 'wage',
    'specialities', 'nationality', 'grow', 'country_code'
]
cols_to_keep = [c for c in col_mini if c in df_player_value.columns]
df_player_mini = df_player_value[cols_to_keep]
df_player_mini = df_player_mini.drop_duplicates(subset="player_name_clean", keep="first")

write_df(df_player_mini, OUTPUT_PATH)
print(f"Saved to {OUTPUT_PATH}")
