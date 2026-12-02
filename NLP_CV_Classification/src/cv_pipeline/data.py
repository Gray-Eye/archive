import re

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

RANDOM_STATE = 42


def extract_main_category(category_tree_string: str) -> str:
    try:
        match = re.findall(r'"([^"]*)"', category_tree_string)
        return match[0].split(">>")[0].strip() if match else "Unknown"
    except (IndexError, TypeError):
        return "Unknown"


def load_and_preprocess_data(
    data_file: str, image_col: str, category_col: str,
) -> tuple[pd.DataFrame, np.ndarray, LabelEncoder]:
    print("--- Loading and Preprocessing Data ---")
    df = pd.read_csv(data_file)
    df_processed = df[[image_col, category_col]].copy()
    df_processed.dropna(inplace=True)
    df_processed["main_category"] = df_processed[category_col].apply(extract_main_category)
    df_processed = df_processed[df_processed["main_category"] != "Unknown"]
    le = LabelEncoder()
    df_processed["target"] = le.fit_transform(df_processed["main_category"])
    result = df_processed[["image", "main_category", "target"]].copy()
    print(f"  Found {len(result)} items across {len(le.classes_)} categories")
    return result, le.classes_, le


def create_train_val_test_split(
    df: pd.DataFrame, stratify_col: str = "target",
    test_size: float = 0.15, val_size: float = 0.15,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    train_val, test = train_test_split(
        df, test_size=test_size, random_state=RANDOM_STATE, stratify=df[stratify_col],
    )
    val_adjusted = val_size / (1.0 - test_size)
    train, val = train_test_split(
        train_val, test_size=val_adjusted, random_state=RANDOM_STATE,
        stratify=train_val[stratify_col],
    )
    print(f"  Train: {len(train)}, Val: {len(val)}, Test: {len(test)}")
    return train, val, test
