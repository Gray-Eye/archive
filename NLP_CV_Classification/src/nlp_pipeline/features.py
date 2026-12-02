from typing import Any

import numpy as np
import pandas as pd
from gensim.models import Word2Vec
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
import tensorflow_hub as hub


BERT_MODEL_NAME = "all-MiniLM-L6-v2"
USE_MODEL_URL = "https://tfhub.dev/google/universal-sentence-encoder/4"

_bert_model: SentenceTransformer | None = None
_use_model = None


def _load_bert() -> SentenceTransformer | None:
    global _bert_model
    if _bert_model is None:
        try:
            _bert_model = SentenceTransformer(BERT_MODEL_NAME)
        except Exception as e:
            print(f"Warning: Could not load BERT model: {e}")
    return _bert_model


def _load_use():
    global _use_model
    if _use_model is None:
        try:
            _use_model = hub.load(USE_MODEL_URL)
        except Exception as e:
            print(f"Warning: Could not load USE model: {e}")
    return _use_model


def _create_feature_dataframe(
    features_matrix: np.ndarray, vectorizer_or_model: Any | None,
    method_type: str, text_column: str, doc_ids: list[str],
) -> pd.DataFrame:
    if features_matrix.size == 0 or features_matrix.shape[0] == 0:
        return pd.DataFrame()
    if method_type in ("BoW", "TF-IDF"):
        data = features_matrix.toarray() if hasattr(features_matrix, "toarray") else features_matrix
        feature_df = pd.DataFrame(
            data, columns=vectorizer_or_model.get_feature_names_out(), index=doc_ids
        )
    elif method_type in ("Word2Vec", "BERT", "USE"):
        cols = [f"{method_type}_{text_column}_feature_{i}" for i in range(features_matrix.shape[1])]
        feature_df = pd.DataFrame(features_matrix, columns=cols, index=doc_ids)
    else:
        return pd.DataFrame()
    feature_df.index.name = "uniq_id"
    return feature_df


def get_bow_features(
    df_processed: pd.DataFrame, text_column: str, max_features: int = 5000
) -> tuple[pd.DataFrame, dict[str, Any]]:
    print(f"  Generating BoW features from '{text_column}'...")
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed["uniq_id"].tolist()
    if not corpus or all(not str(s).strip() for s in corpus):
        return pd.DataFrame(), {}
    vectorizer = CountVectorizer(max_features=max_features)
    features = vectorizer.fit_transform(corpus)
    feature_df = _create_feature_dataframe(features, vectorizer, "BoW", text_column, doc_ids)
    info = {
        "method_name": "BoW", "text_column_used": text_column,
        "vector_shape": features.shape, "vocabulary_size": len(vectorizer.vocabulary_),
        "max_features_configured": max_features, "num_features_in_df": feature_df.shape[1],
    }
    return feature_df, info


def get_tfidf_features(
    df_processed: pd.DataFrame, text_column: str, max_features: int = 5000
) -> tuple[pd.DataFrame, dict[str, Any]]:
    print(f"  Generating TF-IDF features from '{text_column}'...")
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed["uniq_id"].tolist()
    if not corpus or all(not str(s).strip() for s in corpus):
        return pd.DataFrame(), {}
    vectorizer = TfidfVectorizer(max_features=max_features)
    features = vectorizer.fit_transform(corpus)
    feature_df = _create_feature_dataframe(features, vectorizer, "TF-IDF", text_column, doc_ids)
    info = {
        "method_name": "TF-IDF", "text_column_used": text_column,
        "vector_shape": features.shape, "vocabulary_size": len(vectorizer.vocabulary_),
        "max_features_configured": max_features, "num_features_in_df": feature_df.shape[1],
    }
    return feature_df, info


def get_word2vec_embeddings(
    df_processed: pd.DataFrame, tokens_column: str,
    vector_size: int = 100, window: int = 5, min_count: int = 2,
    workers: int = 4, epochs: int = 10,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    print(f"  Generating Word2Vec embeddings from '{tokens_column}'...")
    tokenized_corpus = df_processed[tokens_column].tolist()
    doc_ids = df_processed["uniq_id"].tolist()
    training_corpus = [t for t in tokenized_corpus if len(t) >= min_count]
    if not training_corpus:
        return pd.DataFrame(), {}
    try:
        model = Word2Vec(
            sentences=training_corpus, vector_size=vector_size, window=window,
            min_count=min_count, workers=workers, sg=1, epochs=epochs,
        )
        def _document_vector(tokens: list[str]) -> np.ndarray:
            vecs = [model.wv[w] for w in tokens if w in model.wv]
            return np.mean(vecs, axis=0) if vecs else np.zeros(model.vector_size)
        embeddings = np.array([_document_vector(tokens) for tokens in tokenized_corpus])
        feature_df = _create_feature_dataframe(embeddings, model, "Word2Vec", tokens_column, doc_ids)
        info = {
            "method_name": "Word2Vec", "tokens_column_used": tokens_column,
            "vector_shape": embeddings.shape, "embedding_dimension": vector_size,
            "w2v_model_vocab_size": len(model.wv.index_to_key),
            "window_size": window, "min_word_count": min_count,
            "training_epochs": epochs, "num_features_in_df": feature_df.shape[1],
        }
        return feature_df, info
    except Exception as e:
        print(f"    Word2Vec error: {e}")
        return pd.DataFrame(), {}


def get_bert_embeddings(
    df_processed: pd.DataFrame, text_column: str
) -> tuple[pd.DataFrame, dict[str, Any]]:
    print(f"  Generating BERT embeddings from '{text_column}'...")
    model = _load_bert()
    if model is None:
        return pd.DataFrame(), {}
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed["uniq_id"].tolist()
    if not corpus or all(not str(s).strip() for s in corpus):
        return pd.DataFrame(), {}
    try:
        embeddings = model.encode(corpus, show_progress_bar=False, convert_to_numpy=True)
        feature_df = _create_feature_dataframe(embeddings, None, "BERT", text_column, doc_ids)
        info = {
            "method_name": "BERT", "text_column_used": text_column,
            "vector_shape": embeddings.shape, "model_name": BERT_MODEL_NAME,
            "embedding_dimension": embeddings.shape[1], "num_features_in_df": feature_df.shape[1],
        }
        return feature_df, info
    except Exception as e:
        print(f"    BERT error: {e}")
        return pd.DataFrame(), {}


def get_use_embeddings(
    df_processed: pd.DataFrame, text_column: str
) -> tuple[pd.DataFrame, dict[str, Any]]:
    print(f"  Generating USE embeddings from '{text_column}'...")
    model = _load_use()
    if model is None:
        return pd.DataFrame(), {}
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed["uniq_id"].tolist()
    if not corpus or all(not str(s).strip() for s in corpus):
        return pd.DataFrame(), {}
    try:
        embeddings = model(corpus).numpy()
        feature_df = _create_feature_dataframe(embeddings, None, "USE", text_column, doc_ids)
        info = {
            "method_name": "USE", "text_column_used": text_column,
            "vector_shape": embeddings.shape, "model_url": USE_MODEL_URL,
            "embedding_dimension": embeddings.shape[1], "num_features_in_df": feature_df.shape[1],
        }
        return feature_df, info
    except Exception as e:
        print(f"    USE error: {e}")
        return pd.DataFrame(), {}


def feature_extraction_pipeline(
    processed_df: pd.DataFrame,
) -> tuple[dict[str, pd.DataFrame], dict[str, dict[str, Any]]]:
    print("\n--- Starting Feature Extraction Pipeline ---")
    features_dataframes: dict[str, pd.DataFrame] = {}
    feature_extraction_info: dict[str, dict[str, Any]] = {}
    if processed_df.empty or "uniq_id" not in processed_df.columns:
        return features_dataframes, feature_extraction_info
    pairs: list[tuple[str, str, str]] = [
        ("BoW", "processed_text_lemm", ""),
        ("BoW", "processed_text_stem", ""),
        ("TF-IDF", "processed_text_lemm", ""),
        ("TF-IDF", "processed_text_stem", ""),
        ("Word2Vec", "processed_tokens_lemm", "tokens"),
        ("Word2Vec", "processed_tokens_stem", "tokens"),
        ("USE", "cleaned_description", ""),
        ("BERT", "cleaned_description", ""),
    ]
    for method, col, col_type in pairs:
        key = f"{method}_{col.replace('processed_', '').replace('text_', '').replace('tokens_', '')}"
        if col_type == "tokens":
            df, info = get_word2vec_embeddings(processed_df, tokens_column=col)
        elif method == "BERT":
            df, info = get_bert_embeddings(processed_df, text_column=col)
        elif method == "USE":
            df, info = get_use_embeddings(processed_df, text_column=col)
        elif method == "BoW":
            df, info = get_bow_features(processed_df, text_column=col)
        elif method == "TF-IDF":
            df, info = get_tfidf_features(processed_df, text_column=col)
        else:
            continue
        if not df.empty:
            features_dataframes[key] = df
            feature_extraction_info[key] = info
    return features_dataframes, feature_extraction_info
