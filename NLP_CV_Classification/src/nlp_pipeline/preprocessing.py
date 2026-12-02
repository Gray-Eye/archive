import re
import string
from collections.abc import Callable
from typing import Any

import nltk
import numpy as np
import pandas as pd
from nltk.corpus import stopwords, wordnet
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.preprocessing import LabelEncoder

nltk.data.path.append("C:/Users/guill/nltk_data")

_lemmatizer = WordNetLemmatizer()
_stemmer = PorterStemmer()
_stop_words = set(stopwords.words("english"))


def extract_category_at_level(category_tree_string: str, level: int = 0) -> str:
    try:
        cleaned = category_tree_string.strip("[]\"").replace("\"\"", "\"")
        categories = [c.strip() for c in cleaned.split("\", \"")]
        if categories:
            segments = [c.strip() for c in categories[0].split(">>")]
            if level < len(segments):
                return segments[level]
    except Exception:
        pass
    return "Unknown"


def _get_wordnet_pos(word: str) -> str:
    tag = nltk.pos_tag([word])[0][1][0].upper()
    tag_map: dict[str, str] = {"J": wordnet.ADJ, "N": wordnet.NOUN, "V": wordnet.VERB, "R": wordnet.ADV}
    return tag_map.get(tag, wordnet.NOUN)


def clean_text_basic(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+|https\S+", "", text, flags=re.MULTILINE)
    text = re.sub(r"<.*?>+", "", text)
    text = text.translate(str.maketrans("", "", string.punctuation))
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def preprocess_and_tokenize(text: str, method: str = "lemm") -> list[str]:
    text = str(text).lower()
    text = re.sub(r"\[.*?\]", "", text)
    text = re.sub(r"http\S+|www\S+|https\S+", "", text, flags=re.MULTILINE)
    text = re.sub(r"<.*?>+", "", text)
    text = text.translate(str.maketrans("", "", string.punctuation))
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = word_tokenize(text)
    processed: list[str] = []
    for token in tokens:
        if token not in _stop_words and len(token) > 2:
            if method == "lemm":
                processed.append(_lemmatizer.lemmatize(token, _get_wordnet_pos(token)))
            elif method == "stem":
                processed.append(_stemmer.stem(token))
            else:
                processed.append(token)
    return processed


def get_text_statistics(
    df: pd.DataFrame, text_column: str, tokens_column: str | None = None, prefix: str = ""
) -> dict[str, float]:
    stats: dict[str, float] = {}
    char_lengths = df[text_column].apply(lambda x: len(str(x)))
    stats[f"{prefix}char_length_mean"] = float(char_lengths.mean())
    stats[f"{prefix}char_length_min"] = float(char_lengths.min())
    stats[f"{prefix}char_length_max"] = float(char_lengths.max())
    if tokens_column and tokens_column in df.columns:
        token_counts = df[tokens_column].apply(len)
        all_tokens = [t for sublist in df[tokens_column] for t in sublist]
    else:
        temp_tokens = df[text_column].apply(
            lambda x: word_tokenize(
                str(x).lower().translate(str.maketrans("", "", string.punctuation)).strip()
            )
        )
        token_counts = temp_tokens.apply(len)
        all_tokens = [t for sublist in temp_tokens for t in sublist]
    stats[f"{prefix}token_count_mean"] = float(token_counts.mean())
    stats[f"{prefix}token_count_min"] = float(token_counts.min())
    stats[f"{prefix}token_count_max"] = float(token_counts.max())
    stats[f"{prefix}vocabulary_size"] = float(len(set(all_tokens)))
    return stats


def preprocess_pipeline(
    initial_df: pd.DataFrame, category_column: str, description_column: str, category_level: int = 0
) -> tuple[pd.DataFrame, dict[str, Any]]:
    print("\n--- Starting Preprocessing Pipeline ---")
    info: dict[str, Any] = {
        "initial_rows": initial_df.shape[0],
        "description_column": description_column,
        "category_column": category_column,
        "category_level_extracted": category_level,
    }
    df = initial_df[["uniq_id", description_column, category_column]].copy()
    initial_valid = df.shape[0]
    df.dropna(subset=[description_column, category_column], inplace=True)
    info["rows_after_nan_drop"] = df.shape[0]
    print(f"Rows after NaN drop: {df.shape[0]} (lost {initial_valid - df.shape[0]})")
    if df.empty:
        return pd.DataFrame(), info
    df["description_len_char"] = df[description_column].apply(lambda x: len(str(x)))
    info.update(get_text_statistics(df, description_column, prefix="original_"))
    df["main_category"] = df[category_column].apply(lambda x: extract_category_at_level(x, category_level))
    initial_cat = df.shape[0]
    df = df[df["main_category"] != "Unknown"]
    info["rows_after_category_filter"] = df.shape[0]
    print(f"Rows after category filter: {df.shape[0]} (lost {initial_cat - df.shape[0]})")
    if df.empty:
        return pd.DataFrame(), info
    le = LabelEncoder()
    df["target"] = le.fit_transform(df["main_category"])
    info["unique_categories_count"] = len(le.classes_)
    info["category_mapping"] = dict(zip(le.classes_, [int(x) for x in le.transform(le.classes_)]))
    info["category_names"] = le.classes_.tolist()
    info["category_distribution"] = df["main_category"].value_counts().to_dict()
    print(f"Unique categories: {info['unique_categories_count']}")
    df["cleaned_description"] = df[description_column].apply(clean_text_basic)
    df["processed_tokens_lemm"] = df[description_column].apply(lambda x: preprocess_and_tokenize(x, "lemm"))
    df["processed_text_lemm"] = df["processed_tokens_lemm"].apply(lambda tokens: " ".join(tokens))
    df["len_token_lemm"] = df["processed_tokens_lemm"].apply(len)
    df["processed_tokens_stem"] = df[description_column].apply(lambda x: preprocess_and_tokenize(x, "stem"))
    df["processed_text_stem"] = df["processed_tokens_stem"].apply(lambda tokens: " ".join(tokens))
    df["len_token_stem"] = df["processed_tokens_stem"].apply(len)
    initial_processed = df.shape[0]
    df = df[(df["processed_tokens_lemm"].apply(len) > 0) & (df["processed_tokens_stem"].apply(len) > 0)]
    info["rows_after_empty_text_filter"] = df.shape[0]
    print(f"Rows after empty text filter: {df.shape[0]} (lost {initial_processed - df.shape[0]})")
    if df.empty:
        return pd.DataFrame(), info
    info.update(get_text_statistics(df, "processed_text_lemm", "processed_tokens_lemm", prefix="lemm_"))
    info.update(get_text_statistics(df, "processed_text_stem", "processed_tokens_stem", prefix="stem_"))
    result = df[
        [
            "uniq_id", description_column, category_column, "main_category",
            "processed_text_lemm", "processed_tokens_lemm", "len_token_lemm",
            "processed_text_stem", "processed_tokens_stem", "len_token_stem",
            "cleaned_description", "target", "description_len_char",
        ]
    ].copy()
    return result, info
