import warnings

# Scikit-learn models
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import MultinomialNB, GaussianNB # Need both for different feature types
from sklearn.linear_model import LogisticRegression

# Scikit-learn metrics and utilities
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, classification_report
)
from sklearn.preprocessing import StandardScaler # For scaling features


# Suppress common warnings during model training (e.g., convergence warnings)
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)


# Chapter 1: Preprocessing (Updated - Revisited for `category_names`)

# Basic Libraries
import pandas as pd
import numpy as np
import re
import string
from collections import Counter

# NLTK for text processing
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer, PorterStemmer
from nltk.corpus import wordnet # Required for POS tagging in lemmatization

# Scikit-learn for encoding target
from sklearn.preprocessing import LabelEncoder


# Set NLTK data path
nltk.data.path.append('C:/Users/guill/nltk_data')

# Initialize NLTK tools (global for efficiency)
lemmatizer = WordNetLemmatizer()
stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))


# --- Helper Functions for Preprocessing ---

def extract_category_at_level(category_tree_string, level=0):
    """
    Extracts a category at a specified level from the product_category_tree string.
    Handles various string formats.
    """
    try:
        cleaned_string = category_tree_string.strip('[]"').replace('""', '"')
        categories = [c.strip() for c in cleaned_string.split('", "')]

        if categories:
            first_category_segment = categories[0]
            level_categories = [c.strip() for c in first_category_segment.split('>>')]
            if level < len(level_categories):
                return level_categories[level]
    except Exception:
        pass
    return "Unknown"

def get_wordnet_pos(word):
    """Maps NLTK POS tag to the format required by WordNetLemmatizer."""
    tag = nltk.pos_tag([word])[0][1][0].upper()
    tag_dict = {"J": wordnet.ADJ,
                "N": wordnet.NOUN,
                "V": wordnet.VERB,
                "R": wordnet.ADV}
    return tag_dict.get(tag, wordnet.NOUN)

def clean_text_basic(text):
    """
    Applies basic cleaning: lowercase, remove URLs, HTML, punctuation, numbers, extra whitespace.
    Suitable for models that prefer less aggressive tokenization (e.g., BERT, USE).
    """
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'<.*?>+', '', text)
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def preprocess_and_tokenize(text, method='lemm'):
    """
    Applies aggressive cleaning, tokenization, stop word removal, and either lemmatization or stemming.
    Returns a list of processed tokens.
    """
    text = str(text).lower()
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'<.*?>+', '', text)
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()

    tokens = word_tokenize(text)

    processed_tokens = []
    for token in tokens:
        if token not in stop_words and len(token) > 2:
            if method == 'lemm':
                processed_tokens.append(lemmatizer.lemmatize(token, get_wordnet_pos(token)))
            elif method == 'stem':
                processed_tokens.append(stemmer.stem(token))
            else:
                processed_tokens.append(token)
    return processed_tokens

def get_text_statistics(df, text_column, tokens_column=None, prefix=""):
    """
    Calculates various statistics for a given text column and optionally its tokenized version.

    Args:
        df (pd.DataFrame): The DataFrame to analyze.
        text_column (str): The name of the text column (e.g., 'description').
        tokens_column (str, optional): The name of the column containing lists of tokens.
                                       If None, temporary tokenization is performed.
        prefix (str): Prefix for the dictionary keys (e.g., 'original_', 'lemm_').

    Returns:
        dict: A dictionary containing character length, token count, and vocabulary size statistics.
    """
    stats = {}

    # Character length statistics
    char_lengths = df[text_column].apply(lambda x: len(str(x)))
    stats[f'{prefix}char_length_mean'] = char_lengths.mean()
    stats[f'{prefix}char_length_min'] = char_lengths.min()
    stats[f'{prefix}char_length_max'] = char_lengths.max()

    # Token count and vocabulary size statistics
    if tokens_column and tokens_column in df.columns:
        token_counts = df[tokens_column].apply(len)
        all_tokens = [token for sublist in df[tokens_column] for token in sublist]
    else: # Fallback if tokens column not provided (e.g., for original description)
        temp_tokens = df[text_column].apply(lambda x: word_tokenize(str(x).lower().translate(str.maketrans('', '', string.punctuation)).strip()))
        token_counts = temp_tokens.apply(len)
        all_tokens = [token for sublist in temp_tokens for token in sublist]

    stats[f'{prefix}token_count_mean'] = token_counts.mean()
    stats[f'{prefix}token_count_min'] = token_counts.min()
    stats[f'{prefix}token_count_max'] = token_counts.max()
    stats[f'{prefix}vocabulary_size'] = len(set(all_tokens))

    return stats


# --- Main Preprocessing Pipeline Function ---

def preprocess_pipeline(initial_df, category_column, description_column, category_level=0):
    """
    Executes the full preprocessing pipeline on the input DataFrame.

    Args:
        initial_df (pd.DataFrame): The raw input DataFrame.
        category_column (str): Name of the column containing product category tree.
        description_column (str): Name of the column containing product description.
        category_level (int): The level of category to extract (0 for top-level).

    Returns:
        tuple: A tuple containing:
            - processed_df (pd.DataFrame): DataFrame with processed text and target columns.
            - text_processing_info (dict): Dictionary with various text processing statistics.
    """
    print("\n--- Starting Preprocessing Pipeline ---")

    text_processing_info = {
        'initial_rows': initial_df.shape[0],
        'description_column': description_column,
        'category_column': category_column,
        'category_level_extracted': category_level
    }

    # 1. Create a working copy and select relevant columns
    df = initial_df[['uniq_id', description_column, category_column]].copy()

    # Handle NaNs in critical columns
    initial_valid_rows = df.shape[0]
    df.dropna(subset=[description_column, category_column], inplace=True)
    text_processing_info['rows_after_nan_drop'] = df.shape[0]
    print(f"Rows after dropping NaNs in '{description_column}' or '{category_column}': {df.shape[0]} (lost {initial_valid_rows - df.shape[0]} rows)")

    if df.empty:
        print("DataFrame is empty after dropping NaNs. Exiting preprocessing.")
        return pd.DataFrame(), text_processing_info

    # Calculate initial text statistics and add 'description_len_char' column
    df['description_len_char'] = df[description_column].apply(lambda x: len(str(x)))
    original_text_stats = get_text_statistics(df, description_column, prefix='original_')
    text_processing_info.update(original_text_stats)

    # 2. Extract main_category and create target
    df['main_category'] = df[category_column].apply(lambda x: extract_category_at_level(x, category_level))

    # Drop rows where main_category extraction failed or resulted in "Unknown"
    initial_category_rows = df.shape[0]
    df = df[df['main_category'] != 'Unknown']
    text_processing_info['rows_after_category_filter'] = df.shape[0]
    print(f"Rows after filtering 'Unknown' categories: {df.shape[0]} (lost {initial_category_rows - df.shape[0]} rows)")

    if df.empty:
        print("DataFrame is empty after category filtering. Exiting preprocessing.")
        return pd.DataFrame(), text_processing_info

    # Encode target variable
    le = LabelEncoder()
    df['target'] = le.fit_transform(df['main_category'])
    text_processing_info['unique_categories_count'] = len(le.classes_)
    text_processing_info['category_mapping'] = dict(zip(le.classes_, le.transform(le.classes_)))
    text_processing_info['category_names'] = le.classes_.tolist() # IMPORTANT: Add this for plotting labels
    text_processing_info['category_distribution'] = df['main_category'].value_counts().to_dict()
    print(f"Number of unique categories: {text_processing_info['unique_categories_count']}")
    print("Category distribution:")
    print(df['main_category'].value_counts())

    # 3. Apply cleaning and processing functions
    print("Applying text cleaning and processing...")

    # For BERT/USE embeddings (less aggressive cleaning)
    df['cleaned_description'] = df[description_column].apply(clean_text_basic)

    # For Bag-of-Words, TF-IDF, Word2Vec (aggressive cleaning + lemmatization)
    df['processed_tokens_lemm'] = df[description_column].apply(lambda x: preprocess_and_tokenize(x, method='lemm'))
    df['processed_text_lemm'] = df['processed_tokens_lemm'].apply(lambda tokens: ' '.join(tokens))
    df['len_token_lemm'] = df['processed_tokens_lemm'].apply(len) # New column

    # For Bag-of-Words, TF-IDF, Word2Vec (aggressive cleaning + stemming)
    df['processed_tokens_stem'] = df[description_column].apply(lambda x: preprocess_and_tokenize(x, method='stem'))
    df['processed_text_stem'] = df['processed_tokens_stem'].apply(lambda tokens: ' '.join(tokens))
    df['len_token_stem'] = df['processed_tokens_stem'].apply(len) # New column

    # Drop rows where processed text might be empty after aggressive cleaning
    initial_processed_rows = df.shape[0]
    # Filter for empty lists of tokens as well, not just empty strings
    df = df[(df['processed_tokens_lemm'].apply(len) > 0) & (df['processed_tokens_stem'].apply(len) > 0)]
    text_processing_info['rows_after_empty_text_filter'] = df.shape[0]
    print(f"Rows after filtering empty processed texts: {df.shape[0]} (lost {initial_processed_rows - df.shape[0]} rows)")

    if df.empty:
        print("DataFrame is empty after filtering empty processed texts. Exiting preprocessing.")
        return pd.DataFrame(), text_processing_info


    # 4. Update text_processing_info with post-processing stats using new functions
    lemm_text_stats = get_text_statistics(df, 'processed_text_lemm', 'processed_tokens_lemm', prefix='lemm_')
    text_processing_info.update(lemm_text_stats)

    stem_text_stats = get_text_statistics(df, 'processed_text_stem', 'processed_tokens_stem', prefix='stem_')
    text_processing_info.update(stem_text_stats)

    # Final check on dataframe columns for return, now explicitly including new token list columns
    processed_df = df[['uniq_id', description_column, category_column,
                       'main_category',
                       'processed_text_lemm', 'processed_tokens_lemm', 'len_token_lemm',
                       'processed_text_stem', 'processed_tokens_stem', 'len_token_stem',
                       'cleaned_description', 'target',
                       'description_len_char']].copy()

    print("\n--- Preprocessing Complete ---")
    print("Sample of processed data:")
    print(processed_df.head())
    print("\nText Processing Information:")
    for k, v in text_processing_info.items():
        if isinstance(v, (int, float)):
            print(f"  {k}: {v:.2f}" if isinstance(v, float) else f"  {k}: {v}")
        else:
            print(f"  {k}: {v}")

    return processed_df, text_processing_info


# Chapter 2: Feature Extraction
# Chapter 2: Feature Extraction
# Chapter 2: Feature Extraction

# Chapter 2: Feature Extraction (Updated)

# Basic Libraries
import pandas as pd
import numpy as np
import re
import string

# Scikit-learn for encoding methods
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

# Gensim for Word2Vec
from gensim.models import Word2Vec

# Sentence Transformers for BERT-like embeddings
try:
    from sentence_transformers import SentenceTransformer
    # Global instance for BERT model to avoid reloading for each call
    BERT_MODEL_NAME = 'all-MiniLM-L6-v2'
    bert_model = SentenceTransformer(BERT_MODEL_NAME)
except ImportError:
    print("SentenceTransformers not installed. BERT embeddings will be skipped.")
    bert_model = None
except Exception as e:
    print(f"Error loading SentenceTransformer model '{BERT_MODEL_NAME}': {e}. BERT embeddings will be skipped.")
    bert_model = None

# TensorFlow Hub for Universal Sentence Encoder (USE)
try:
    import tensorflow_hub as hub
    # Global instance for USE model to avoid reloading for each call
    USE_MODEL_URL = "https://tfhub.dev/google/universal-sentence-encoder/4"
    use_model = hub.load(USE_MODEL_URL)
except ImportError:
    print("TensorFlow or TensorFlow Hub not installed. USE embeddings will be skipped.")
    use_model = None
except Exception as e:
    print(f"Error loading USE model from '{USE_MODEL_URL}': {e}. USE embeddings will be skipped.")
    use_model = None


# --- Dedicated Functions for Each Feature Extraction Method ---

def _create_feature_dataframe(features_matrix, vectorizer_or_model, method_type, text_column_name, doc_ids):
    """Helper to convert feature matrix to DataFrame with appropriate columns/index."""
    if features_matrix.size == 0 or features_matrix.shape[0] == 0:
        return pd.DataFrame()

    if method_type in ['BoW', 'TF-IDF']:
        # For sparse matrices, convert toarray()
        data = features_matrix.toarray() if hasattr(features_matrix, 'toarray') else features_matrix
        feature_df = pd.DataFrame(data,
                                  columns=vectorizer_or_model.get_feature_names_out(),
                                  index=doc_ids)
    elif method_type in ['Word2Vec', 'BERT', 'USE']:
        cols = [f'{method_type}_{text_column_name}_feature_{i}' for i in range(features_matrix.shape[1])]
        feature_df = pd.DataFrame(features_matrix,
                                  columns=cols,
                                  index=doc_ids)
    else:
        feature_df = pd.DataFrame()

    feature_df.index.name = 'uniq_id'
    return feature_df


def get_bow_features(df_processed, text_column, max_features=5000):
    """
    Extracts Bag-of-Words (BoW) features from the specified text column (string form)
    and returns a DataFrame along with its info.
    """
    print(f"  Generating BoW features from '{text_column}' (string format)...")
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed['uniq_id'].tolist()

    if not corpus or all(not str(s).strip() for s in corpus):
        print(f"    Corpus is empty or contains only whitespace for '{text_column}'. Skipping BoW.")
        return pd.DataFrame(), {}

    vectorizer = CountVectorizer(max_features=max_features)
    features = vectorizer.fit_transform(corpus)

    feature_df = _create_feature_dataframe(features, vectorizer, 'BoW', text_column, doc_ids)

    info = {
        'method_name': 'BoW',
        'text_column_used': text_column,
        'vector_shape': features.shape,
        'vocabulary_size': len(vectorizer.vocabulary_),
        'max_features_configured': max_features,
        'sparsity_ratio': 1 - (features.nnz / (features.shape[0] * features.shape[1])) if features.shape[0]*features.shape[1] > 0 else 1.0,
        'num_features_in_df': feature_df.shape[1]
    }
    return feature_df, info

def get_tfidf_features(df_processed, text_column, max_features=5000):
    """
    Extracts TF-IDF features from the specified text column (string form)
    and returns a DataFrame along with its info.
    """
    print(f"  Generating TF-IDF features from '{text_column}' (string format)...")
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed['uniq_id'].tolist()

    if not corpus or all(not str(s).strip() for s in corpus):
        print(f"    Corpus is empty or contains only whitespace for '{text_column}'. Skipping TF-IDF.")
        return pd.DataFrame(), {}

    vectorizer = TfidfVectorizer(max_features=max_features)
    features = vectorizer.fit_transform(corpus)

    feature_df = _create_feature_dataframe(features, vectorizer, 'TF-IDF', text_column, doc_ids)

    info = {
        'method_name': 'TF-IDF',
        'text_column_used': text_column,
        'vector_shape': features.shape,
        'vocabulary_size': len(vectorizer.vocabulary_),
        'max_features_configured': max_features,
        'sparsity_ratio': 1 - (features.nnz / (features.shape[0] * features.shape[1])) if features.shape[0]*features.shape[1] > 0 else 1.0,
        'num_features_in_df': feature_df.shape[1]
    }
    return feature_df, info

def get_word2vec_embeddings(df_processed, tokens_column,
                            vector_size=100, window=5, min_count=2, workers=4, epochs=10):
    """
    Trains a Word2Vec model, generates document embeddings by averaging word vectors,
    from the specified tokenized column (list of words), and returns a DataFrame along with its info.
    """
    print(f"  Generating Word2Vec embeddings from '{tokens_column}' (list of words format)...")
    tokenized_corpus = df_processed[tokens_column].tolist()
    doc_ids = df_processed['uniq_id'].tolist()

    # Filter out empty token lists or lists with single short words for model training
    tokenized_corpus_for_training = [tokens for tokens in tokenized_corpus if len(tokens) >= min_count]

    if not tokenized_corpus_for_training:
        print(f"    Filtered corpus is empty for Word2Vec training (min_count={min_count}) for '{tokens_column}'. Skipping Word2Vec.")
        return pd.DataFrame(), {}

    try:
        model = Word2Vec(sentences=tokenized_corpus_for_training, vector_size=vector_size, window=window,
                         min_count=min_count, workers=workers, sg=1, epochs=epochs) # sg=1 for Skip-gram

        # Function to create a document vector from a list of tokens
        def document_vector(tokens, w2v_model):
            doc_vector = []
            for word in tokens:
                if word in w2v_model.wv:
                    doc_vector.append(w2v_model.wv[word])
            # Handle cases where no words in tokens are in model's vocabulary
            return np.mean(doc_vector, axis=0) if doc_vector else np.zeros(w2v_model.vector_size)

        embeddings = np.array([document_vector(tokens, model) for tokens in tokenized_corpus])

        feature_df = _create_feature_dataframe(embeddings, model, 'Word2Vec', tokens_column, doc_ids)

        info = {
            'method_name': 'Word2Vec',
            'tokens_column_used': tokens_column,
            'vector_shape': embeddings.shape,
            'embedding_dimension': vector_size,
            'w2v_model_vocab_size': len(model.wv.index_to_key),
            'window_size': window,
            'min_word_count': min_count,
            'training_epochs': epochs,
            'num_features_in_df': feature_df.shape[1]
        }
        return feature_df, info

    except Exception as e:
        print(f"    Error during Word2Vec training or embedding generation for '{tokens_column}': {e}. Skipping Word2Vec.")
        return pd.DataFrame(), {}

def get_bert_embeddings(df_processed, text_column):
    """
    Generates BERT-like embeddings using Sentence Transformers from the specified text column (string form)
    and returns a DataFrame along with its info.
    """
    print(f"  Generating BERT embeddings from '{text_column}' (string format)...")
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed['uniq_id'].tolist()

    if bert_model is None:
        print(f"    BERT model not loaded. Skipping BERT embeddings for '{text_column}'.")
        return pd.DataFrame(), {}

    if not corpus or all(not str(s).strip() for s in corpus):
        print(f"    Corpus is empty or contains only whitespace for '{text_column}'. Skipping BERT.")
        return pd.DataFrame(), {}

    try:
        embeddings = bert_model.encode(corpus, show_progress_bar=False, convert_to_numpy=True)

        feature_df = _create_feature_dataframe(embeddings, None, 'BERT', text_column, doc_ids)

        info = {
            'method_name': 'BERT',
            'text_column_used': text_column,
            'vector_shape': embeddings.shape,
            'model_name': BERT_MODEL_NAME,
            'embedding_dimension': embeddings.shape[1],
            'num_features_in_df': feature_df.shape[1]
        }
        return feature_df, info
    except Exception as e:
        print(f"    Error during BERT embedding generation for '{text_column}': {e}. Skipping BERT.")
        return pd.DataFrame(), {}

def get_use_embeddings(df_processed, text_column):
    """
    Generates Universal Sentence Encoder (USE) embeddings from the specified text column (string form)
    and returns a DataFrame along with its info.
    """
    print(f"  Generating USE embeddings from '{text_column}' (string format)...")
    corpus = df_processed[text_column].tolist()
    doc_ids = df_processed['uniq_id'].tolist()

    if use_model is None:
        print(f"    USE model not loaded. Skipping USE embeddings for '{text_column}'.")
        return pd.DataFrame(), {}

    if not corpus or all(not str(s).strip() for s in corpus):
        print(f"    Corpus is empty or contains only whitespace for '{text_column}'. Skipping USE.")
        return pd.DataFrame(), {}

    try:
        embeddings = use_model(corpus).numpy()

        feature_df = _create_feature_dataframe(embeddings, None, 'USE', text_column, doc_ids)

        info = {
            'method_name': 'USE',
            'text_column_used': text_column,
            'vector_shape': embeddings.shape,
            'model_url': USE_MODEL_URL,
            'embedding_dimension': embeddings.shape[1],
            'num_features_in_df': feature_df.shape[1]
        }
        return feature_df, info
    except Exception as e:
        print(f"    Error during USE embedding generation for '{text_column}': {e}. Skipping USE.")
        return pd.DataFrame(), {}


# --- Main Feature Extraction Pipeline Function ---

def feature_extraction_pipeline(processed_df):
    """
    Executes the full feature extraction pipeline, generating DataFrames for each method.

    Args:
        processed_df (pd.DataFrame): DataFrame with preprocessed text columns (from Chapter 1).
        category_column_name (str): Original category column name (for context).
        description_column_name (str): Original description column name (for context).

    Returns:
        tuple: A tuple containing:
            - features_dataframes (dict): Dictionary where keys are method_textcolumn names (e.g., 'BoW_lemm')
                                          and values are feature DataFrames.
            - feature_extraction_info (dict): Dictionary with information for each generated feature set.
    """
    print("\n--- Starting Feature Extraction Pipeline ---")

    features_dataframes = {}
    feature_extraction_info = {}

    if processed_df.empty:
        print("Processed DataFrame is empty. Skipping feature extraction.")
        return features_dataframes, feature_extraction_info

    # Ensure 'uniq_id' is available for indexing the feature DataFrames
    if 'uniq_id' not in processed_df.columns:
        print("Required column 'uniq_id' not found in processed_df. Cannot proceed with feature extraction.")
        return {}, {}

    # Check for text content in required columns before processing
    text_cols_to_check = {
        'processed_text_lemm': processed_df['processed_text_lemm'].apply(lambda x: len(str(x).strip()) > 0).all(),
        'processed_tokens_lemm': processed_df['processed_tokens_lemm'].apply(lambda x: len(x) > 0).all(),
        'processed_text_stem': processed_df['processed_text_stem'].apply(lambda x: len(str(x).strip()) > 0).all(),
        'processed_tokens_stem': processed_df['processed_tokens_stem'].apply(lambda x: len(x) > 0).all(),
        'cleaned_description': processed_df['cleaned_description'].apply(lambda x: len(str(x).strip()) > 0).all()
    }

    if not all(text_cols_to_check.values()):
        print("Warning: Some required text columns appear empty or contain only whitespace after preprocessing. This may affect feature generation.")
        print(f"Columns with issues: {[col for col, is_ok in text_cols_to_check.items() if not is_ok]}")


    # 1. Bag-of-Words
    print("\nProcessing Bag-of-Words (BoW)...")
    bow_lemm_df, bow_lemm_info = get_bow_features(processed_df, text_column='processed_text_lemm')
    if not bow_lemm_df.empty:
        features_dataframes['BoW_lemm'] = bow_lemm_df
        feature_extraction_info['BoW_lemm'] = bow_lemm_info

    bow_stem_df, bow_stem_info = get_bow_features(processed_df, text_column='processed_text_stem')
    if not bow_stem_df.empty:
        features_dataframes['BoW_stem'] = bow_stem_df
        feature_extraction_info['BoW_stem'] = bow_stem_info

    # 2. TF-IDF
    print("\nProcessing TF-IDF...")
    tfidf_lemm_df, tfidf_lemm_info = get_tfidf_features(processed_df, text_column='processed_text_lemm')
    if not tfidf_lemm_df.empty:
        features_dataframes['TF-IDF_lemm'] = tfidf_lemm_df
        feature_extraction_info['TF-IDF_lemm'] = tfidf_lemm_info

    tfidf_stem_df, tfidf_stem_info = get_tfidf_features(processed_df, text_column='processed_text_stem')
    if not tfidf_stem_df.empty:
        features_dataframes['TF-IDF_stem'] = tfidf_stem_df
        feature_extraction_info['TF-IDF_stem'] = tfidf_stem_info

    # 3. Word2Vec
    print("\nProcessing Word2Vec embeddings...")
    w2v_lemm_df, w2v_lemm_info = get_word2vec_embeddings(processed_df, tokens_column='processed_tokens_lemm')
    if not w2v_lemm_df.empty:
        features_dataframes['Word2Vec_lemm'] = w2v_lemm_df
        feature_extraction_info['Word2Vec_lemm'] = w2v_lemm_info

    w2v_stem_df, w2v_stem_info = get_word2vec_embeddings(processed_df, tokens_column='processed_tokens_stem')
    if not w2v_stem_df.empty:
        features_dataframes['Word2Vec_stem'] = w2v_stem_df
        feature_extraction_info['Word2Vec_stem'] = w2v_stem_info

    # 4. Universal Sentence Encoder (USE)
    print("\nProcessing USE embeddings...")
    use_cleaned_df, use_cleaned_info = get_use_embeddings(processed_df, text_column='cleaned_description')
    if not use_cleaned_df.empty:
        features_dataframes['USE_cleaned'] = use_cleaned_df
        feature_extraction_info['USE_cleaned'] = use_cleaned_info

    # 5. BERT
    print("\nProcessing BERT embeddings...")
    bert_cleaned_df, bert_cleaned_info = get_bert_embeddings(processed_df, text_column='cleaned_description')
    if not bert_cleaned_df.empty:
        features_dataframes['BERT_cleaned'] = bert_cleaned_df
        feature_extraction_info['BERT_cleaned'] = bert_cleaned_info

    print("\n--- Feature Extraction Complete ---")
    print("\nSummary of Extracted Feature DataFrames:")
    for name, df in features_dataframes.items():
        print(f"  Method_Column: {name}, DataFrame Shape: {df.shape}, Index: '{df.index.name}'")

    print("\nDetailed Feature Extraction Information:")
    for method_name, info in feature_extraction_info.items():
        print(f"\n--- {method_name} Details ---")
        for k, v in info.items():
            if isinstance(v, float):
                print(f"  {k}: {v:.4f}")
            else:
                print(f"  {k}: {v}")

    return features_dataframes, feature_extraction_info


# 3 Analysis





# Chapter 3: Dataframes Analysis

# Basic Libraries
import pandas as pd
import numpy as np

# Plotting
import matplotlib.pyplot as plt
import seaborn as sns

# Scikit-learn for dimensionality reduction
from sklearn.manifold import TSNE


# --- Functions for DataFrame Analysis ---
# --- Cleaned up and consolidated Imports ---
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.manifold import TSNE
import matplotlib.patheffects as pe # For text outlines


# --- analyze_feature_dataframe (No changes, as it was fine) ---
def analyze_feature_dataframe(feature_df, name):
    """
    Provides relevant and useful information about a feature DataFrame.

    Args:
        feature_df (pd.DataFrame): The feature DataFrame to analyze.
        name (str): The name of the feature set (e.g., 'BoW_lemm').

    Returns:
        dict: A dictionary containing key statistics of the DataFrame.
    """
    print(f"\n--- Analyzing Feature DataFrame: {name} ---")
    stats = {}

    if feature_df.empty:
        print(f"  DataFrame '{name}' is empty. No statistics to show.")
        return stats

    stats['name'] = name
    stats['shape'] = feature_df.shape
    stats['index_name'] = feature_df.index.name
    stats['num_features'] = feature_df.shape[1]
    stats['num_samples'] = feature_df.shape[0]

    print(f"  Shape: {feature_df.shape}")
    print(f"  Index Name: {feature_df.index.name}")
    print(f"  Number of features (columns): {feature_df.shape[1]}")
    print(f"  Number of samples (rows): {feature_df.shape[0]}")

    # Check for NaNs
    nan_count = feature_df.isnull().sum().sum()
    stats['nan_count'] = nan_count
    print(f"  Total NaN values: {nan_count}")
    if nan_count > 0:
        print("  Warning: Contains NaN values. This may affect subsequent steps.")

    # Calculate basic descriptive statistics for numerical columns
    if feature_df.shape[1] > 0: # Check if there are any columns
        stats['mean_of_features'] = feature_df.values.mean()
        stats['std_of_features'] = feature_df.values.std()
        stats['min_of_features'] = feature_df.values.min()
        stats['max_of_features'] = feature_df.values.max()

        print(f"  Mean feature value: {stats['mean_of_features']:.4f}")
        print(f"  Std dev feature value: {stats['std_of_features']:.4f}")
        print(f"  Min feature value: {stats['min_of_features']:.4f}")
        print(f"  Max feature value: {stats['max_of_features']:.4f}")
    else:
        print("  No numerical features to describe.")
        stats['mean_of_features'] = 'N/A'
        stats['std_of_features'] = 'N/A'
        stats['min_of_features'] = 'N/A'
        stats['max_of_features'] = 'N/A'


    # Special info for sparse matrices (BoW/TF-IDF)
    if 'BoW' in name or 'TF-IDF' in name:
        zero_count = (feature_df == 0).sum().sum()
        total_elements = feature_df.shape[0] * feature_df.shape[1]
        if total_elements > 0:
            sparsity_ratio = zero_count / total_elements
            stats['sparsity_ratio'] = sparsity_ratio
            print(f"  Sparsity Ratio (approx): {sparsity_ratio:.4f} (proportion of zero values)")

            # Average non-zero features per document
            non_zero_per_doc = (feature_df != 0).sum(axis=1)
            stats['avg_non_zero_features_per_doc'] = non_zero_per_doc.mean()
            print(f"  Average non-zero features per document: {non_zero_per_doc.mean():.2f}")
        else:
            stats['sparsity_ratio'] = 1.0
            stats['avg_non_zero_features_per_doc'] = 0.0

    return stats

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.manifold import TSNE
import matplotlib.patheffects as pe

def plot_tsne_2d(feature_df, target_labels, category_names, feature_set_name, n_components=2):
    """
    Reduces feature dimensions to 2D using t-SNE and plots them, colored by true labels.
    Creates a full-screen plot with category labels integrated directly onto the graph.

    Args:
        feature_df (pd.DataFrame): Feature DataFrame to plot.
        target_labels (pd.Series or np.array): Encoded numerical target labels.
        category_names (list): List of category names corresponding to target_labels.
        feature_set_name (str): Name of the feature set for the plot title.
        n_components (int): Number of dimensions for t-SNE (default 2).
    """
    if feature_df.empty or feature_df.shape[0] < 2:
        print(f"Skipping t-SNE plot for '{feature_set_name}': Insufficient samples ({feature_df.shape[0]} < 2).")
        return

    n_samples = feature_df.shape[0]
    if n_samples < n_components + 1:
        print(f"Skipping t-SNE plot for '{feature_set_name}': Samples ({n_samples}) less than n_components+1 ({n_components+1}).")
        return

    perplexity_val = min(30, n_samples - 1)
    if perplexity_val < 5:
        print(f"Skipping t-SNE plot for '{feature_set_name}': Perplexity too low ({perplexity_val}). Minimum 5 required.")
        return

    print(f"\n--- Generating t-SNE plot for {feature_set_name} ---")

    aligned_target_labels = target_labels.loc[feature_df.index]
    tsne = TSNE(n_components=n_components, random_state=42, perplexity=perplexity_val, n_iter=300)

    try:
        reduced_features = tsne.fit_transform(feature_df)
    except ValueError as e:
        print(f"Error during t-SNE fitting for '{feature_set_name}': {e}")
        return

    # Create a full-screen figure
    fig = plt.figure(figsize=(20, 20))  # Large base size
    mng = plt.get_current_fig_manager()
    try:
        mng.full_screen_toggle()  # Attempt to maximize window (backend-dependent)
    except AttributeError:
        print("Full-screen toggle not supported by backend. Using maximized figure size.")

    # Add axes that fill the entire figure
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94])  # Tight margins to maximize plot area

    sns.scatterplot(
        x=reduced_features[:, 0],
        y=reduced_features[:, 1],
        hue=aligned_target_labels,
        palette=sns.color_palette("viridis", n_colors=len(category_names)),
        legend=True,  # Keep legend for clarity
        alpha=0.7,
        s=100,  # Larger points for visibility
        ax=ax
    )

    ax.set_title(f't-SNE Projection of {feature_set_name} Features', fontsize=24, pad=25)
    ax.set_xlabel('t-SNE Component 1', fontsize=18)
    ax.set_ylabel('t-SNE Component 2', fontsize=18)
    ax.tick_params(axis='both', labelsize=16)
    ax.set_aspect('equal', adjustable='box')
    ax.grid(True, linestyle='--', alpha=0.6)

    unique_encoded_labels = sorted(aligned_target_labels.unique())
    palette_colors = sns.color_palette("viridis", n_colors=len(category_names))

    for encoded_label in unique_encoded_labels:
        category_name = category_names[encoded_label]
        category_points = reduced_features[aligned_target_labels == encoded_label]

        if len(category_points) > 0:
            centroid_x = category_points[:, 0].mean()
            centroid_y = category_points[:, 1].mean()
            color = palette_colors[encoded_label % len(palette_colors)]

            ax.text(
                centroid_x, centroid_y,
                category_name,
                color='white',
                fontsize=16,
                weight='bold',
                ha='center',
                va='center',
                bbox=dict(facecolor=color, alpha=0.7, edgecolor='none', boxstyle='round,pad=0.4'),
                path_effects=[pe.Stroke(linewidth=3, foreground='black'), pe.Normal()]
            )

    plt.show()

def dataframes_analysis_pipeline(features_dataframes, processed_df_for_targets, processing_info):
    """
    Analyzes each feature DataFrame and generates t-SNE plots.

    Args:
        features_dataframes (dict): Dictionary of feature DataFrames from Chapter 2.
        processed_df_for_targets (pd.DataFrame): Processed DataFrame from Chapter 1,
                                                containing 'target' and 'uniq_id' columns.
        processing_info (dict): Text_processing_info from Chapter 1,
                                containing 'category_names' for plotting labels.

    Returns:
        dict: Analysis statistics for each feature DataFrame.
    """
    print("\n\n===== CHAPTER 3: DATAFRAMES ANALYSIS =====")

    if not features_dataframes:
        print("No feature DataFrames provided for analysis. Skipping Chapter 3.")
        return {}

    if 'target' not in processed_df_for_targets.columns or 'uniq_id' not in processed_df_for_targets.columns:
        print("Processed DataFrame missing 'target' or 'uniq_id' column. Cannot perform full analysis.")
        return {}

    target_labels = processed_df_for_targets.set_index('uniq_id')['target']
    category_names = processing_info.get('category_names', [])

    if not category_names:
        print("Warning: 'category_names' not found in processing_info. Plot legends may not be accurate.")
        category_names = [f'Category {i}' for i in sorted(target_labels.unique())]

    all_analysis_results = {}

    for name, df in features_dataframes.items():
        if not df.empty:
            analysis_stats = analyze_feature_dataframe(df, name)
            all_analysis_results[name] = analysis_stats

            if not target_labels.empty and df.index.isin(target_labels.index).all():
                plot_tsne_2d(df, target_labels, category_names, name)
            else:
                print(f"Skipping t-SNE for {name}: Target labels not aligned or missing for all samples.")
        else:
            print(f"\nSkipping analysis for empty DataFrame: {name}")

    print("\n===== DATAFRAMES ANALYSIS COMPLETE =====")
    return all_analysis_results

# Scikit-learn for clustering and evaluation
from sklearn.cluster import KMeans
from sklearn import metrics
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
from sklearn.manifold import TSNE # For plotting, imported from Chapter 3's needs


# --- Functions for Unsupervised Clustering ---

def kmeans_evaluation_metrics_plot(data_matrix, k_range, random_state=42, n_init='auto', dataset_name="features"):
    """
    Performs KMeans clustering for a range of cluster sizes (k_range)
    and plots various internal evaluation metrics (Inertia, Silhouette, CH, DB).
    This function is for *exploring* the optimal k, not for comparison with true labels.

    Args:
        data_matrix (pd.DataFrame or np.array): The input data for clustering.
        k_range (iterable of int): The number of clusters (k) to test.
        random_state (int): The random state for KMeans.
        n_init (int or str): Number of times KMeans is run with different centroid seeds.
        dataset_name (str): Identifier for the dataset, used in plot titles.
    """
    # Ensure data_matrix is a numpy array for consistent behavior
    if isinstance(data_matrix, pd.DataFrame):
        data_matrix = data_matrix.values

    if data_matrix.shape[0] < 2:
        print(f"Skipping KMeans metric plots for '{dataset_name}': Insufficient samples ({data_matrix.shape[0]} < 2).")
        return

    inertia_scores = []
    silhouette_scores = []
    calinski_harabasz_scores = []
    davies_bouldin_scores = []

    k_values = sorted(list(k_range))
    if not k_values:
        print(f"Warning: Empty k_range for '{dataset_name}'. No metrics will be calculated.")
        return

    print(f"Calculating internal KMeans metrics for k in {k_values} for {dataset_name}...")

    for k in k_values:
        if k < 1:
            print(f"  Skipping k={k}: Number of clusters must be at least 1.")
            continue
        if k > data_matrix.shape[0]:
            print(f"  Skipping k={k}: Number of clusters cannot exceed number of samples ({data_matrix.shape[0]}).")
            inertia_scores.append(np.nan)
            silhouette_scores.append(np.nan)
            calinski_harabasz_scores.append(np.nan)
            davies_bouldin_scores.append(np.nan)
            continue

        print(f"  Processing k = {k}...")
        try:
            km = KMeans(n_clusters=k, random_state=random_state, n_init=n_init, algorithm='lloyd')
            km.fit(data_matrix)
            inertia_scores.append(km.inertia_)

            if k > 1 and len(np.unique(km.labels_)) > 1: # Silhouette, CH, DB require > 1 cluster and > 1 unique label
                silhouette_scores.append(metrics.silhouette_score(data_matrix, km.labels_))
                calinski_harabasz_scores.append(metrics.calinski_harabasz_score(data_matrix, km.labels_))
                davies_bouldin_scores.append(metrics.davies_bouldin_score(data_matrix, km.labels_))
            else:
                silhouette_scores.append(np.nan)
                calinski_harabasz_scores.append(np.nan)
                davies_bouldin_scores.append(np.nan)
        except Exception as e:
            print(f"    Error during KMeans for k={k} on {dataset_name}: {e}. Appending NaN for scores.")
            inertia_scores.append(np.nan)
            silhouette_scores.append(np.nan)
            calinski_harabasz_scores.append(np.nan)
            davies_bouldin_scores.append(np.nan)

    # Plotting the metrics
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle(f'K-Means Clustering Metrics for {dataset_name}', fontsize=16)

    plots = [
        (inertia_scores, 'Inertia (Elbow Method)', 'Inertia'),
        (silhouette_scores, 'Silhouette Score', 'Silhouette Score'),
        (calinski_harabasz_scores, 'Calinski-Harabasz Score', 'Calinski-Harabasz Score'),
        (davies_bouldin_scores, 'Davies-Bouldin Score (Lower is Better)', 'Davies-Bouldin Score')
    ]

    for i, (scores, title, ylabel) in enumerate(plots):
        row, col = divmod(i, 2)
        axes[row, col].plot(k_values, scores, marker='o')
        axes[row, col].set_title(title)
        axes[row, col].set_xlabel('Number of Clusters (k)')
        axes[row, col].set_ylabel(ylabel)
        axes[row, col].set_xticks(k_values)

    plt.tight_layout(rect=[0, 0, 1, 0.95]) # Adjust for suptitle
    plt.show()



# --- Helper Functions (Re-defining plot_tsne_2d from Chapter 3 for completeness) ---

def plot_tsne_2d_cluster(feature_df, target_labels, category_names, feature_set_name, n_components=2, cluster_labels=None):
    """
    Reduces feature dimensions to 2D using t-SNE and plots them, colored by true labels
    and optionally by cluster labels. Ensures the plot is square.

    Args:
        feature_df (pd.DataFrame): The feature DataFrame to plot.
        target_labels (pd.Series or np.array): Encoded numerical true target labels.
        category_names (list): List of original category names corresponding to target_labels.
        feature_set_name (str): Name of the feature set for the plot title.
        n_components (int): Number of dimensions for t-SNE (default 2).
        cluster_labels (np.array, optional): Cluster labels from KMeans. If provided,
                                             a second subplot showing clustering results will be added.
    """
    if feature_df.empty or feature_df.shape[0] < 2:
        print(f"Skipping t-SNE plot for '{feature_set_name}': Insufficient samples ({feature_df.shape[0]} < 2).")
        return

    n_samples = feature_df.shape[0]
    if n_samples < n_components + 1:
        print(f"Skipping t-SNE plot for '{feature_set_name}': Samples ({n_samples}) less than n_components+1 ({n_components+1}).")
        return

    perplexity_val = min(30, n_samples - 1)
    if perplexity_val <= 0:
        print(f"Skipping t-SNE plot for '{feature_set_name}': Perplexity value is too low or zero ({perplexity_val}).")
        return

    print(f"\n--- Generating t-SNE plot for {feature_set_name} ---")

    # Ensure consistency between feature_df and target_labels indices
    aligned_target_labels = target_labels.loc[feature_df.index]

    tsne = TSNE(n_components=n_components, random_state=42, perplexity=perplexity_val, n_iter=300)

    # Convert DataFrame to numpy array if it's not already
    features_array = feature_df.values # .values extracts numpy array

    try:
        reduced_features = tsne.fit_transform(features_array)
    except ValueError as e:
        print(f"Error during t-SNE fitting for '{feature_set_name}': {e}")
        print("This often happens if there's no variance in data or too many identical points after reduction.")
        return

    num_plots = 2 if cluster_labels is not None else 1
    fig, axes = plt.subplots(1, num_plots, figsize=(6 * num_plots, 6)) # Fixed size for square plot
    if num_plots == 1: # Adjust for single plot case
        axes = [axes]

    # Plot 1: Colored by True Categories
    ax1 = axes[0]
    scatter1 = sns.scatterplot(
        x=reduced_features[:, 0], y=reduced_features[:, 1],
        hue=aligned_target_labels,
        palette=sns.color_palette("viridis", n_colors=len(category_names)),
        legend="full",
        alpha=0.7,
        ax=ax1
    )
    ax1.set_aspect('equal', adjustable='box') # Ensure square aspect
    ax1.set_title(f'True Categories ({feature_set_name})', fontsize=12)
    ax1.set_xlabel('t-SNE Component 1')
    ax1.set_ylabel('t-SNE Component 2')
    handles1, _ = ax1.get_legend_handles_labels()
    unique_encoded_labels = sorted(aligned_target_labels.unique())
    present_category_names = [category_names[i] for i in unique_encoded_labels if i < len(category_names)]
    ax1.legend(handles=handles1, labels=present_category_names, title="True Categories", bbox_to_anchor=(1.05, 1), loc='upper left')

    # Plot 2: Colored by K-Means Clusters (if cluster_labels provided)
    if num_plots == 2:
        ax2 = axes[1]
        scatter2 = sns.scatterplot(
            x=reduced_features[:, 0], y=reduced_features[:, 1],
            hue=cluster_labels,
            palette=sns.color_palette("viridis", n_colors=len(np.unique(cluster_labels))),
            legend="full",
            alpha=0.7,
            ax=ax2
        )
        ax2.set_aspect('equal', adjustable='box') # Ensure square aspect
        ax2.set_title(f'K-Means Clusters ({feature_set_name})', fontsize=12)
        ax2.set_xlabel('t-SNE Component 1')
        ax2.set_ylabel('t-SNE Component 2')
        handles2, _ = ax2.get_legend_handles_labels()
        ax2.legend(handles=handles2, labels=sorted(np.unique(cluster_labels)), title="Cluster IDs", bbox_to_anchor=(1.05, 1), loc='upper left')

    plt.suptitle(f't-SNE Projection of {feature_set_name} Features', fontsize=16, y=1.02)
    plt.tight_layout(rect=[0, 0, 0.85, 0.98]) # Adjusted rect for main title and legends
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.show()


def perform_kmeans_and_evaluate(feature_df, true_labels, category_names, feature_set_name, n_true_categories, random_state=42, n_init='auto'):
    """
    Performs K-Means clustering with k=n_true_categories and evaluates against true labels.
    Also plots the t-SNE projection colored by true labels and cluster labels.

    Args:
        feature_df (pd.DataFrame): The feature DataFrame for clustering.
        true_labels (pd.Series): The true numerical target labels (aligned with feature_df.index).
        category_names (list): List of original category names.
        feature_set_name (str): Name of the feature set (e.g., 'BoW_lemm').
        n_true_categories (int): The number of actual unique categories to use as 'k'.
        random_state (int): Random state for KMeans.
        n_init (int or str): Number of initializations for KMeans.

    Returns:
        dict: A dictionary of evaluation metrics (ARI, NMI).
    """
    print(f"\n--- Performing K-Means Clustering for {feature_set_name} (k={n_true_categories}) ---")

    if feature_df.empty or feature_df.shape[0] < n_true_categories:
        print(f"  Skipping clustering for {feature_set_name}: Insufficient samples ({feature_df.shape[0]}) for {n_true_categories} clusters.")
        return {}
    if n_true_categories < 2:
        print(f"  Skipping clustering for {feature_set_name}: Cannot perform meaningful clustering with k < 2 (k={n_true_categories}).")
        return {}

    # Ensure true_labels are aligned with the feature_df's index
    aligned_true_labels = true_labels.loc[feature_df.index]

    try:
        kmeans = KMeans(n_clusters=n_true_categories, random_state=random_state, n_init=n_init, algorithm='lloyd')
        cluster_labels = kmeans.fit_predict(feature_df.values) # Use .values for numpy array input
    except Exception as e:
        print(f"  Error during KMeans fitting for {feature_set_name}: {e}. Skipping evaluation.")
        return {}

    # Evaluation metrics
    ari = adjusted_rand_score(aligned_true_labels, cluster_labels)
    nmi = normalized_mutual_info_score(aligned_true_labels, cluster_labels)

    print(f"  Adjusted Rand Index (ARI): {ari:.4f}")
    print(f"  Normalized Mutual Information (NMI): {nmi:.4f}")

    # Comparison with actual categories (Contingency Matrix / Crosstab)
    contingency_matrix = pd.crosstab(aligned_true_labels, cluster_labels,
                                     rownames=['Actual Category (Encoded)'], colnames=['Cluster ID'])
    print("\n  Contingency Matrix (Actual vs. Cluster):")
    print(contingency_matrix)

    # Plot t-SNE projection with true labels and cluster labels
    plot_tsne_2d_cluster(feature_df, aligned_true_labels, category_names, feature_set_name, cluster_labels=cluster_labels)

    return {"ARI": ari, "NMI": nmi}


# --- Main Unsupervised Clustering Pipeline Function ---

def unsupervised_clustering_pipeline(features_dataframes, processed_df_for_targets, processing_info,
                                     k_range_for_exploration=range(2, 10), random_state=42, n_init='auto'):
    """
    Executes the unsupervised clustering pipeline for all feature sets.

    Args:
        features_dataframes (dict): Dictionary of feature DataFrames from Chapter 2.
        processed_df_for_targets (pd.DataFrame): The processed DataFrame from Chapter 1,
                                                 containing 'target' and 'uniq_id' columns.
        processing_info (dict): The text_processing_info from Chapter 1,
                                containing 'category_names' and 'unique_categories_count'.
        k_range_for_exploration (iterable): Range of k values for plotting internal metrics.
        random_state (int): Random state for KMeans.
        n_init (int or str): Number of initializations for KMeans.

    Returns:
        dict: A dictionary containing evaluation results for each feature set.
    """
    print("\n\n===== CHAPTER 4: UNSUPERVISED CLUSTERING =====")

    if not features_dataframes:
        print("No feature DataFrames provided for clustering. Skipping Chapter 4.")
        return {}

    if 'target' not in processed_df_for_targets.columns or 'uniq_id' not in processed_df_for_targets.columns:
        print("Processed DataFrame missing 'target' or 'uniq_id' column. Cannot perform clustering.")
        return {}

    true_labels = processed_df_for_targets.set_index('uniq_id')['target']
    category_names = processing_info.get('category_names', [])
    n_true_categories = processing_info.get('unique_categories_count', 0)

    if n_true_categories < 2:
        print(f"Only {n_true_categories} unique categories found. Skipping clustering for comparison with true labels as it's not meaningful.")
        # We can still run kmeans_evaluation_metrics_plot for k_range_for_exploration if desired
        # but the core comparison part will be skipped.

    clustering_results = {}

    for name, df in features_dataframes.items():
        if not df.empty:
            # 1. Plot internal metrics for finding 'optimal' K (for exploration)
            # This is optional but good practice to show elbow/silhouette scores etc.
            # Using only a subset of features for demonstration if there are too many
            print(f"\n--- Exploring K for {name} (Internal Metrics) ---")
            if df.shape[0] >= np.max(list(k_range_for_exploration)) + 1: # Ensure enough samples for max k
                 kmeans_evaluation_metrics_plot(df, k_range_for_exploration, random_state, n_init, dataset_name=name)
            else:
                 print(f"  Skipping internal metrics plot for {name}: Not enough samples ({df.shape[0]}) for the specified k_range ({k_range_for_exploration}).")


            # 2. Perform clustering using the actual number of categories and evaluate
            if n_true_categories >= 2: # Only if meaningful to compare with true labels
                print(f"\n--- Main Clustering & Evaluation for {name} ---")
                results = perform_kmeans_and_evaluate(
                    feature_df=df,
                    true_labels=true_labels,
                    category_names=category_names,
                    feature_set_name=name,
                    n_true_categories=n_true_categories,
                    random_state=random_state,
                    n_init=n_init
                )
                if results:
                    clustering_results[name] = results
            else:
                print(f"\nSkipping main clustering evaluation for {name}: Only {n_true_categories} unique categories found.")
        else:
            print(f"\nSkipping clustering for empty DataFrame: {name}")

    print("\n===== UNSUPERVISED CLUSTERING COMPLETE =====")
    return clustering_results


# --- Classification Helper Functions ---
# Make sure you have the necessary imports
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             classification_report, confusion_matrix, roc_auc_score)
# Assuming you have the other model imports like LogisticRegression, etc. in your full script.

def train_and_evaluate_model(X, y, model, model_name, feature_set_name, category_names, random_state=42):
    """
    Trains a given classification model and evaluates its performance on a test set,
    after splitting the data into training, validation, and test sets.

    Args:
        X (pd.DataFrame): Feature DataFrame.
        y (pd.Series): Target labels.
        model: Scikit-learn classifier instance.
        model_name (str): Name of the classifier (e.g., 'Logistic Regression').
        feature_set_name (str): Name of the feature set (e.g., 'BoW_lemm').
        category_names (list): List of actual category names for report/matrix.
        random_state (int): Random state for train-test split.

    Returns:
        tuple: (accuracy, precision, recall, f1, conf_matrix, roc_auc, classification_report_text).
               Returns None for any metric if an error occurs or it's not applicable.
    """
    print(f"  Training {model_name} with {feature_set_name}...")

    # Ensure X and y are aligned by index before splitting
    common_indices = X.index.intersection(y.index)
    X_aligned = X.loc[common_indices]
    y_aligned = y.loc[common_indices]

    if X_aligned.empty or len(y_aligned.unique()) < 2:
        print(f"    Skipping {model_name} for {feature_set_name}: Insufficient data or less than 2 classes after alignment.")
        return None, None, None, None, None, None, None

    # Handle small number of samples per class for stratification
    min_samples_per_class = y_aligned.value_counts().min()
    stratify_arg = y_aligned

    ### CORRECTED ###: Define split ratios for a 3-way split (e.g., 60% train, 20% validation, 20% test)
    test_size = 0.15  # 15% of the data will be for the test set
    validation_size = 0.20 # 20% of the data will be for the validation set

    if min_samples_per_class < 3: # Need at least 3 samples in the smallest class for a 3-way stratified split
        print(f"    Warning: Not enough samples per class for stratification ({min_samples_per_class}). Proceeding with non-stratified split.")
        stratify_arg = None # Cannot stratify if a class has too few samples
        if y_aligned.shape[0] < 3:
            print(f"    Not enough total samples ({y_aligned.shape[0]}) to perform a 3-way split. Skipping.")
            return None, None, None, None, None, None, None

    ### CORRECTED ###: Step 1: Split data into a temporary training set (train+validation) and the final test set.
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X_aligned, y_aligned,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify_arg
    )

    ### CORRECTED ###: Step 2: Split the temporary training set into the final training and validation sets.
    # The new test_size for this split must be calculated relative to the size of X_train_val
    relative_val_size = validation_size / (1 - test_size)

    # We must stratify on y_train_val for this second split
    stratify_arg_2 = y_train_val if stratify_arg is not None else None

    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val,
        test_size=relative_val_size,
        random_state=random_state, # Use the same random state for a deterministic split
        stratify=stratify_arg_2
    )

    print(f"    Data split completed. Shapes: Train={X_train.shape}, Validation={X_val.shape}, Test={X_test.shape}")

    # Final check if split resulted in empty sets
    if X_train.empty or X_test.empty or X_val.empty:
        print(f"    Skipping {model_name} for {feature_set_name}: Train, validation, or test set is empty after split.")
        return None, None, None, None, None, None, None

    try:
        # The model is trained ONLY on the training set.
        model.fit(X_train, y_train)

        # The final evaluation is performed ONLY on the unseen test set.
        # The validation set (X_val, y_val) is held out. It can be used for
        # hyperparameter tuning or early stopping in a more advanced setup.
        y_pred = model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='macro', zero_division=0)
        recall = recall_score(y_test, y_pred, average='macro', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='macro', zero_division=0)

        target_names_for_report = [category_names[i] for i in sorted(y_test.unique()) if i < len(category_names)]
        report_text = classification_report(y_test, y_pred, target_names=target_names_for_report, zero_division=0)

        conf_matrix = confusion_matrix(y_test, y_pred, labels=sorted(y_aligned.unique()))

        roc_auc = None
        if hasattr(model, 'predict_proba') and len(y_test.unique()) > 1:
            try:
                y_proba = model.predict_proba(X_test)
                roc_auc = roc_auc_score(y_test, y_proba, multi_class='ovr', average='macro', labels=model.classes_)
            except ValueError as e:
                print(f"    Warning: ROC AUC calculation failed for {model_name} on {feature_set_name}: {e}. Skipping ROC AUC.")
                roc_auc = np.nan
            except AttributeError as e:
                 print(f"    Warning: ROC AUC calculation failed for {model_name} on {feature_set_name} (model.classes_ missing): {e}. Skipping ROC AUC.")
                 roc_auc = np.nan
        else:
            roc_auc = np.nan

        return accuracy, precision, recall, f1, conf_matrix, roc_auc, report_text

    except Exception as e:
        print(f"    An error occurred during training or evaluation of {model_name} with {feature_set_name}: {e}")
        return None, None, None, None, None, None, None


# --- Main Supervised Classification Pipeline Function ---

def supervised_classification_pipeline(features_dataframes, processed_df_for_targets, processing_info, random_state=42):
    """
    Executes the supervised classification pipeline across all feature sets and models.

    Args:
        features_dataframes (dict): Dictionary of feature DataFrames from Chapter 2.
        processed_df_for_targets (pd.DataFrame): The processed DataFrame from Chapter 1,
                                                 containing 'target' and 'uniq_id' columns.
        processing_info (dict): The text_processing_info from Chapter 1,
                                containing 'category_names'.
        random_state (int): Random state for reproducibility.

    Returns:
        tuple: A tuple containing:
            - overview_table (pd.DataFrame): Table summarizing all classification metrics.
            - confusion_matrix_dictionary (dict): Dictionary of all generated confusion matrices.
            - roc_auc_dictionary (dict): Dictionary of all generated ROC AUC scores.
            - full_classification_reports (dict): Dictionary of all classification reports.
    """
    print("\n\n===== CHAPTER 5: SUPERVISED CLASSIFICATION =====")

    if not features_dataframes:
        print("No feature DataFrames provided. Skipping supervised classification.")
        return pd.DataFrame(), {}, {}, {}

    if 'target' not in processed_df_for_targets.columns or 'uniq_id' not in processed_df_for_targets.columns:
        print("Processed DataFrame missing 'target' or 'uniq_id' column. Cannot perform classification.")
        return pd.DataFrame(), {}, {}, {}

    # Prepare target labels: align by 'uniq_id' index
    y_true_series = processed_df_for_targets.set_index('uniq_id')['target']
    category_names = processing_info.get('category_names', [])

    if len(y_true_series.unique()) < 2:
        print("Only one unique category found. Supervised classification is not applicable. Skipping.")
        return pd.DataFrame(), {}, {}, {}

    all_results = []
    confusion_matrix_dictionary = {}
    roc_auc_dictionary = {}
    full_classification_reports = {}

    # Define base classifiers (Naive Bayes will be adapted per feature type)
    base_classifiers = {
        'Logistic Regression': LogisticRegression(random_state=random_state, max_iter=1000, multi_class='ovr', solver='liblinear'),
        'Random Forest Classifier': RandomForestClassifier(random_state=random_state, n_estimators=100),
        'SVM': SVC(random_state=random_state, probability=True), # probability=True is needed for ROC AUC but is computationally expensive
    }

    # Iterate through each feature set
    for feature_set_name, X_df in features_dataframes.items():
        if X_df.empty or X_df.shape[0] < 2:
            print(f"\nSkipping classification for empty or too small feature set: {feature_set_name} (Shape: {X_df.shape})")
            continue

        print(f"\nProcessing feature set: {feature_set_name} (Shape: {X_df.shape})")

        # Determine if scaling is needed and if it's sparse for Naive Bayes choice
        current_X = X_df.copy()
        is_sparse_like = ('BoW' in feature_set_name or 'TF-IDF' in feature_set_name)
        needs_scaling = any(method in feature_set_name for method in ['Word2Vec', 'USE', 'BERT'])

        if needs_scaling:
            print(f"  Scaling features for {feature_set_name}...")
            # StandardScaler is generally good for embedding methods
            scaler = StandardScaler()
            current_X[:] = scaler.fit_transform(current_X)

        # Clone base classifiers to ensure fresh instances for each run
        classifiers_for_run = {name: model.__class__(**model.get_params()) for name, model in base_classifiers.items()}

        # Add appropriate Naive Bayes classifier
        nb_model_name = ''
        if is_sparse_like:
            # MultinomialNB expects non-negative (count-like) data
            classifiers_for_run['Naive Bayes'] = MultinomialNB()
            nb_model_name = 'Multinomial Naive Bayes'
        else: # For embeddings
            # GaussianNB is for continuous, Gaussian-distributed data
            classifiers_for_run['Naive Bayes'] = GaussianNB()
            nb_model_name = 'Gaussian Naive Bayes'

        # Iterate through each model
        for model_key, model_instance in classifiers_for_run.items():
            model_display_name = model_key # Default display name
            if model_key == 'Naive Bayes':
                model_display_name = nb_model_name # Use specific NB name for display

            accuracy, precision, recall, f1, conf_matrix, roc_auc, report_text = \
                train_and_evaluate_model(current_X, y_true_series, model_instance,
                                         model_display_name, feature_set_name,
                                         category_names, random_state)

            if accuracy is not None: # If evaluation was successful
                all_results.append({
                    'Feature Set': feature_set_name,
                    'Model': model_display_name,
                    'Accuracy': accuracy,
                    'Precision (Macro)': precision,
                    'Recall (Macro)': recall,
                    'F1-Score (Macro)': f1,
                    'ROC AUC (OvR Macro)': roc_auc # Will be NaN if not applicable
                })
                # Store confusion matrix and ROC AUC in dictionaries
                key = f"{feature_set_name}_{model_display_name.replace(' ', '_')}"
                confusion_matrix_dictionary[key] = conf_matrix
                roc_auc_dictionary[key] = roc_auc
                full_classification_reports[key] = report_text

    overview_table = pd.DataFrame(all_results)

    print("\n\n===== SUPERVISED CLASSIFICATION COMPLETE =====")
    print("\n--- Overview of Classification Performance ---")
    if not overview_table.empty:
        # Sort by F1-Score for easier comparison
        print(overview_table.sort_values(by='F1-Score (Macro)', ascending=False).round(4).to_string())
    else:
        print("No classification results to display.")

    print("\n--- Stored Artifacts Summary ---")
    print(f"Total Confusion Matrices stored: {len(confusion_matrix_dictionary)}")
    print(f"Total ROC AUC Scores stored: {len(roc_auc_dictionary)}")
    print(f"Total Classification Reports stored: {len(full_classification_reports)}")
    # To view keys and content:
    # print("\nSample Confusion Matrix keys:", list(confusion_matrix_dictionary.keys())[:5])
    # print("\nSample ROC AUC keys:", list(roc_auc_dictionary.keys())[:5])
    # print("\nSample Classification Report keys:", list(full_classification_reports.keys())[:5])

    return overview_table, confusion_matrix_dictionary, roc_auc_dictionary, full_classification_reports
# Make sure you have these imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, RandomizedSearchCV, PredefinedSplit
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix
from scipy.stats import loguniform

def tune_and_evaluate_svm(features_df_dict, target_df, info_dict, feature_set_name, random_state=42):
    """
    Tunes an SVM model using RandomizedSearchCV, visualizes the results with boxplots,
    and then evaluates the best model on the held-out test set.

    Args:
        features_df_dict (dict): Dictionary of all feature DataFrames.
        target_df (pd.DataFrame): DataFrame containing the 'target' and 'uniq_id' columns.
        info_dict (dict): Dictionary containing 'category_names'.
        feature_set_name (str): The key for the specific feature DataFrame to use (e.g., 'BERT_cleaned').
        random_state (int): The random state for reproducibility, must match the main pipeline.
    """
    print(f"\n\n===== CHAPTER 6: HYPERPARAMETER TUNING FOR {feature_set_name} SVM =====")

    # --- Steps 1, 2, 3 and 4 are identical to the previous version ---
    # 1. Prepare Data
    print("\n1. Preparing Data...")
    X = features_df_dict[feature_set_name]
    y = target_df.set_index('uniq_id')['target']
    category_names = info_dict.get('category_names', [])
    common_indices = X.index.intersection(y.index)
    X_aligned = X.loc[common_indices]
    y_aligned = y.loc[common_indices]
    print(f"  Data aligned. Shape of features (X): {X_aligned.shape}")

    # 2. Re-create the 3-Way Split
    print("\n2. Re-creating Train, Validation, and Test splits...")
    test_size, validation_size = 0.20, 0.20
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X_aligned, y_aligned, test_size=test_size, random_state=random_state, stratify=y_aligned
    )
    relative_val_size = validation_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=relative_val_size, random_state=random_state, stratify=y_train_val
    )
    print(f"  Split complete. Shapes: Train={X_train.shape}, Validation={X_val.shape}, Test={X_test.shape}")

    # 3. Feature Scaling
    print("\n3. Scaling features...")
    scaler = StandardScaler()
    X_train_scaled, X_val_scaled, X_test_scaled = scaler.fit_transform(X_train), scaler.transform(X_val), scaler.transform(X_test)
    print("  Scaling complete.")

    # 4. Hyperparameter Tuning with RandomizedSearchCV
    print("\n4. Starting hyperparameter tuning with RandomizedSearchCV...")
    param_distributions = {'C': loguniform(1e-1, 1e3), 'gamma': loguniform(1e-4, 1e-1), 'kernel': ['rbf']}
    X_search_space = np.vstack((X_train_scaled, X_val_scaled))
    y_search_space = pd.concat([y_train, y_val])
    pds = PredefinedSplit(test_fold=[-1] * len(X_train) + [0] * len(X_val))

    # NOTE: The scoring metric here determines the Y-axis of your plot.
    # The original request was for 'accuracy', but the search was optimizing for 'f1_macro'.
    # Plotting the metric you are optimizing for is most logical.
    scoring_metric = 'f1_macro'

    random_search = RandomizedSearchCV(
        estimator=SVC(probability=True, random_state=random_state),
        param_distributions=param_distributions, n_iter=50, cv=pds, scoring=scoring_metric,
        n_jobs=-1, random_state=random_state, refit=True, verbose=1
    )
    random_search.fit(X_search_space, y_search_space)

    print("\n--- Tuning Results ---")
    print(f"  Best {scoring_metric} on Validation Set: {random_search.best_score_:.4f}")
    print("  Best Hyperparameters Found:")
    print(random_search.best_params_)

    # 4.5. --- Visualize Tuning Results with Boxplots --- ### REFINED VISUALIZATION ###
    print("\n4.5. Visualizing Hyperparameter Performance...")

    results_df = pd.DataFrame(random_search.cv_results_)

    # To create meaningful boxplots, we bin the continuous hyperparameter values.
    # We use `pd.qcut` to create bins with (approximately) the same number of observations.
    try:
        results_df['C_bin'] = pd.qcut(results_df['param_C'], q=6, duplicates='drop', labels=False)
        results_df['gamma_bin'] = pd.qcut(results_df['param_gamma'], q=6, duplicates='drop', labels=False)

        # Get the actual bin range labels for plotting
        c_bin_labels = pd.qcut(results_df['param_C'], q=6, duplicates='drop').cat.categories.to_list()
        gamma_bin_labels = pd.qcut(results_df['param_gamma'], q=6, duplicates='drop').cat.categories.to_list()

        fig, axes = plt.subplots(1, 2, figsize=(18, 7))
        fig.suptitle(f'Hyperparameter Performance (Validation Set Score: {scoring_metric})', fontsize=16)

        # Plot for 'C'
        sns.boxplot(ax=axes[0], data=results_df, x='C_bin', y='mean_test_score')
        axes[0].set_title('Performance by "C" Bins')
        axes[0].set_xlabel('C (Binned)')
        axes[0].set_ylabel(f'Score ({scoring_metric})')
        axes[0].set_xticklabels([f"{b.left:.2f}, {b.right:.2f}]" for b in c_bin_labels], rotation=45, ha="right")
        axes[0].grid(axis='y', linestyle='--', alpha=0.7)

        # Plot for 'gamma'
        sns.boxplot(ax=axes[1], data=results_df, x='gamma_bin', y='mean_test_score')
        axes[1].set_title('Performance by "Gamma" Bins')
        axes[1].set_xlabel('Gamma (Binned)')
        axes[1].set_ylabel(f'Score ({scoring_metric})')
        axes[1].set_xticklabels([f"{b.left:.3e}, {b.right:.3e}]" for b in gamma_bin_labels], rotation=45, ha="right")
        axes[1].grid(axis='y', linestyle='--', alpha=0.7)

        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        plt.show()

    except Exception as e:
        print(f"  Could not generate boxplots. Reason: {e}")
        print("  This can happen if there are not enough unique values to create bins.")

    # 5. --- Final Evaluation on the Test Set --- (Identical)
    print("\n5. Evaluating the best model on the unseen Test Set...")
    best_model = random_search.best_estimator_
    y_pred_test = best_model.predict(X_test_scaled)
    target_names_for_report = [category_names[i] for i in sorted(y_aligned.unique())]

    print("\n--- Final Performance Report (Test Set) ---")
    print(classification_report(y_test, y_pred_test, target_names=target_names_for_report))

    print("--- Confusion Matrix (Test Set) ---")
    conf_matrix_test = confusion_matrix(y_test, y_pred_test, labels=sorted(y_aligned.unique()))
    conf_matrix_df = pd.DataFrame(conf_matrix_test, index=target_names_for_report, columns=target_names_for_report)
    print(conf_matrix_df)

    print("\n===== HYPERPARAMETER TUNING COMPLETE =====")

    return best_model, random_search.best_params_


########## IMAGES ######################### IMAGES ######################### IMAGES ###############
########## IMAGES ######################### IMAGES ######################### IMAGES ###############
########## IMAGES ######################### IMAGES ######################### IMAGES ###############

import cv2
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

def resize_and_pad(image: np.ndarray, target_size: int = 224) -> np.ndarray:
    """
    Resizes an image while maintaining its aspect ratio, then pads the shorter sides
    with content-aware (reflection) padding to make it a square of target_size.
    Finally, ensures the image is exactly target_size x target_size.

    Args:
        image (np.ndarray): The input image as a NumPy array (H, W, C).
        target_size (int): The desired square dimension (e.g., 224 for 224x224).

    Returns:
        np.ndarray: The processed image as a NumPy array (target_size, target_size, C).
    """
    h, w, _ = image.shape

    # Determine the larger dimension and calculate scale factor
    if h > w:
        scale = target_size / h
        new_h, new_w = target_size, int(w * scale)
    else:
        scale = target_size / w
        new_h, new_w = int(h * scale), target_size

    # Resize image maintaining aspect ratio
    resized_img = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

    # Calculate padding amounts for centering
    pad_h = target_size - new_h
    pad_w = target_size - new_w

    pad_top = pad_h // 2
    pad_bottom = pad_h - pad_top
    pad_left = pad_w // 2
    pad_right = pad_w - pad_left

    # Apply content-aware padding (BORDER_REFLECT)
    padded_img = cv2.copyMakeBorder(
        resized_img,
        top=pad_top,
        bottom=pad_bottom,
        left=pad_left,
        right=pad_right,
        borderType=cv2.BORDER_REFLECT
    )

    # Final resize to ensure exact target_size x target_size
    if padded_img.shape[0] != target_size or padded_img.shape[1] != target_size:
        processed_img = cv2.resize(padded_img, (target_size, target_size), interpolation=cv2.INTER_AREA)
    else:
        processed_img = padded_img

    return processed_img

from typing import Tuple

def train_test_valid_split(
    data_df: pd.DataFrame,
    target_column: str,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Divides a DataFrame into training, validation, and test sets with specified ratios,
    stratifying by a target column.

    Args:
        data_df (pd.DataFrame): The input DataFrame containing your data.
        target_column (str): The name of the column to use for stratification (e.g., 'main_category').
        train_ratio (float): Proportion of the dataset to include in the training split.
        val_ratio (float): Proportion of the dataset to include in the validation split.
        test_ratio (float): Proportion of the dataset to include in the test split.
        random_state (int): Controls the shuffling applied to the data before splitting.

    Returns:
        tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]: A tuple containing
        (train_df, val_df, test_df).

    Raises:
        ValueError: If `target_column` is not in `data_df` or if ratios do not sum to 1.
    """
    if target_column not in data_df.columns:
        raise ValueError(f"Column '{target_column}' not found in the DataFrame.")

    # Ensure ratios sum to 1 (allowing for floating point inaccuracies)
    if not 0.99 <= (train_ratio + val_ratio + test_ratio) <= 1.01:
        raise ValueError("Train, validation, and test ratios must sum approximately to 1.0.")

    # Check for categories with insufficient samples for stratification
    min_samples_per_category = data_df[target_column].value_counts()
    for category, count in min_samples_per_category.items():
        # A rough check: Each split needs at least 1 sample of a category.
        # So, for 3 splits, a category should ideally have at least 3 samples.
        if count < 2: # At least 2 for a minimal two-part split
             print(f"Warning: Category '{category}' has only {count} sample(s). "
                   f"Stratification might not be perfect for this category across all splits.")

    # Step 1: Split into Training and Temporary (Validation + Test) sets
    temp_ratio = val_ratio + test_ratio
    train_df, temp_df = train_test_split(
        data_df,
        test_size=temp_ratio,
        random_state=random_state,
        stratify=data_df[target_column]
    )

    # Step 2: Split the Temporary set into Validation and Test sets
    # The test_size here is the ratio of 'test_ratio' to the 'temp_ratio'
    val_test_ratio_in_temp = test_ratio / temp_ratio
    val_df, test_df = train_test_split(
        temp_df,
        test_size=val_test_ratio_in_temp,
        random_state=random_state,
        stratify=temp_df[target_column]
    )

    return train_df, val_df, test_df



## IMAGE - MACHINE LEARNING

# project_functions.py

# ==============================================================================
# IMPORTS
# ==============================================================================
import os
import pandas as pd
import numpy as np
import cv2
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
import warnings
import re

# Scikit-learn imports
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.manifold import TSNE
from sklearn.cluster import MiniBatchKMeans
from sklearn.mixture import GaussianMixture
from sklearn.metrics import confusion_matrix, accuracy_score, adjusted_rand_score, classification_report
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.naive_bayes import MultinomialNB
from scipy.optimize import linear_sum_assignment

# UMAP is a separate library
import umap

warnings.filterwarnings('ignore')
sns.set_theme(style="whitegrid")

# ==============================================================================
# CONSTANTS
# ==============================================================================
RANDOM_STATE = 42
TARGET_IMG_SIZE = 224
VOCABULARY_SIZE = 200

# ==============================================================================
# DATA PREPARATION FUNCTIONS
# ==============================================================================
def extract_main_category(category_tree_string):
    """Extracts the top-level category from the product_category_tree string."""
    try:
        main_category_str = re.findall(r'"([^"]*)"', category_tree_string)[0]
        return main_category_str.split('>>')[0].strip()
    except (IndexError, TypeError):
        return "Unknown"

def load_and_preprocess_data(data_file, image_col, category_col):
    """Loads and preprocesses the data for the image classification task."""
    print("--- Starting Data Preprocessing ---")
    try:
        df = pd.read_csv(data_file)
        print(f"Initial dataset loaded with {df.shape[0]} rows.")
    except FileNotFoundError:
        print(f"Error: The data file '{data_file}' was not found.")
        return pd.DataFrame(), None

    required_cols = ['uniq_id', image_col, category_col]
    df_processed = df[required_cols].copy()
    df_processed.dropna(subset=[image_col, category_col], inplace=True)
    print(f"Rows after dropping NaNs: {df_processed.shape[0]}")

    df_processed['main_category'] = df_processed[category_col].apply(extract_main_category)
    df_processed = df_processed[df_processed['main_category'] != "Unknown"]
    print(f"Rows after filtering 'Unknown' categories: {df_processed.shape[0]}")

    le = LabelEncoder()
    df_processed['target'] = le.fit_transform(df_processed['main_category'])

    category_mapping = dict(zip(le.classes_, le.transform(le.classes_)))
    print(f"Found {len(category_mapping)} unique categories.")
    print("Category Mapping:", category_mapping)

    final_df = df_processed[['uniq_id', 'image', 'main_category', 'target']].copy()
    print("\n--- Preprocessing Complete ---")
    return final_df, le.classes_

# ==============================================================================
# CHAPTER 1: DATA SPLITTING
# ==============================================================================
def create_train_val_test_split(df, stratify_col, test_size=0.20, val_size=0.15):
    """Splits a DataFrame into train, validation, and test sets."""
    train_val_df, test_df = train_test_split(
        df, test_size=test_size, random_state=RANDOM_STATE, stratify=df[stratify_col]
    )
    val_size_adjusted = val_size / (1.0 - test_size)
    train_df, val_df = train_test_split(
        train_val_df, test_size=val_size_adjusted, random_state=RANDOM_STATE, stratify=train_val_df[stratify_col]
    )
    print(f"Data split complete:")
    print(f"  - Training set size:   {len(train_df)} ({len(train_df)/len(df):.0%})")
    print(f"  - Validation set size: {len(val_df)} ({len(val_df)/len(df):.0%})")
    print(f"  - Test set size:       {len(test_df)} ({len(test_df)/len(df):.0%})")
    return train_df, val_df, test_df

# ==============================================================================
# CHAPTER 2: IMAGE UTILITIES & AUGMENTATION
# ==============================================================================
def resize_and_pad(image: np.ndarray, target_size: int = 224) -> np.ndarray:
    h, w, _ = image.shape
    if h > w:
        scale = target_size / h; new_h, new_w = target_size, int(w * scale)
    else:
        scale = target_size / w; new_h, new_w = int(h * scale), target_size
    resized_img = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    pad_h = target_size - new_h; pad_w = target_size - new_w
    pad_top, pad_left = pad_h // 2, pad_w // 2
    padded_img = cv2.copyMakeBorder(resized_img, top=pad_top, bottom=pad_h-pad_top, left=pad_left, right=pad_w-pad_left, borderType=cv2.BORDER_REFLECT)
    if padded_img.shape[0] != target_size or padded_img.shape[1] != target_size:
        return cv2.resize(padded_img, (target_size, target_size), interpolation=cv2.INTER_AREA)
    return padded_img

def augment_image(image: np.ndarray) -> np.ndarray:
    """Applies a random set of augmentations to an image."""
    augmented_image = image.copy()
    if np.random.rand() > 0.5: augmented_image = cv2.flip(augmented_image, 1)
    angle = np.random.uniform(-10, 10)
    h, w = augmented_image.shape[:2]
    M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
    augmented_image = cv2.warpAffine(augmented_image, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    return augmented_image

# ==============================================================================
# CHAPTER 3: FEATURE EXTRACTION (BoVW)
# ==============================================================================
def get_feature_extractor(method='sift'):
    if method.lower() == 'sift': return cv2.SIFT_create()
    if method.lower() == 'orb': return cv2.ORB_create(nfeatures=VOCABULARY_SIZE * 5)
    raise ValueError(f"Unknown feature extraction method: {method}")

def extract_descriptors_for_vocab(df, image_dir, extractor, augment=False):
    print(f"Extracting descriptors for vocabulary (Augment: {augment})...")
    all_descriptors = []
    for img_name in tqdm(df['image']):
        img_bgr = cv2.imread(os.path.join(image_dir, img_name))
        if img_bgr is None: continue
        img_processed = resize_and_pad(img_bgr)
        if augment: img_processed = augment_image(img_processed)
        img_gray = cv2.cvtColor(img_processed, cv2.COLOR_BGR2GRAY)
        _, des = extractor.detectAndCompute(img_gray, None)
        if des is not None: all_descriptors.append(des)
    return np.vstack(all_descriptors)

def build_visual_vocabulary(descriptors):
    print(f"Building vocabulary with {VOCABULARY_SIZE} words...")
    kmeans = MiniBatchKMeans(n_clusters=VOCABULARY_SIZE, random_state=RANDOM_STATE, batch_size=256, n_init=10).fit(descriptors)
    print("Vocabulary built.")
    return kmeans

def create_bovw_histograms(df, image_dir, extractor, vocabulary):
    n_clusters = vocabulary.n_clusters
    feature_matrix = np.zeros((len(df), n_clusters), "float32")
    print("Creating feature histograms...")
    for i, img_name in enumerate(tqdm(df['image'])):
        img_bgr = cv2.imread(os.path.join(image_dir, img_name))
        if img_bgr is None: continue
        img_processed = resize_and_pad(img_bgr)
        img_gray = cv2.cvtColor(img_processed, cv2.COLOR_BGR2GRAY)
        _, des = extractor.detectAndCompute(img_gray, None)
        if des is not None:
            words = vocabulary.predict(des)
            hist, _ = np.histogram(words, bins=np.arange(n_clusters + 1))
            feature_matrix[i] = hist
    return pd.DataFrame(feature_matrix, index=df.index)

def run_bovw_feature_extraction(train_df, val_df, test_df, image_dir):
    all_feature_data = {}
    for method in ['sift', 'orb']:
        try:
            print(f"\n===== Processing features for: {method.upper()} =====")
            extractor = get_feature_extractor(method)
            train_descriptors = extract_descriptors_for_vocab(train_df, image_dir, extractor, augment=True)
            vocabulary = build_visual_vocabulary(train_descriptors)
            X_train_counts = create_bovw_histograms(train_df, image_dir, extractor, vocabulary)
            X_val_counts = create_bovw_histograms(val_df, image_dir, extractor, vocabulary)
            X_test_counts = create_bovw_histograms(test_df, image_dir, extractor, vocabulary)

            print("Applying TF-IDF transformation...")
            tfidf = TfidfTransformer(sublinear_tf=True)
            X_train_tfidf = tfidf.fit_transform(X_train_counts)
            X_val_tfidf = tfidf.transform(X_val_counts)
            X_test_tfidf = tfidf.transform(X_test_counts)

            all_feature_data[method] = {
                'X_train': pd.DataFrame(X_train_tfidf.toarray(), index=train_df.index),
                'X_val': pd.DataFrame(X_val_tfidf.toarray(), index=val_df.index),
                'X_test': pd.DataFrame(X_test_tfidf.toarray(), index=test_df.index)
            }
            print(f"--- {method.upper()} feature extraction complete ---")
        except (ValueError, cv2.error) as e:
            print(f"Could not process '{method}': {e}")
    return all_feature_data

# ==============================================================================
# CHAPTER 4: ANALYSIS & VISUALIZATION
# ==============================================================================
def plot_embedding(embedding, labels, title):
    plt.figure(figsize=(10, 8))
    scatter = plt.scatter(embedding[:, 0], embedding[:, 1], c=labels, cmap='viridis', s=15, alpha=0.7)
    plt.legend(*scatter.legend_elements(), title="Categories")
    plt.title(title)
    plt.show()

def run_dimensionality_reduction(feature_data, test_df):
    print("--- Chapter 4: Starting Dimensionality Reduction ---")
    y_test_labels = test_df['target'].values
    for feat_method, data in feature_data.items():
        X_test = data['X_test']
        if X_test.empty: continue
        print(f"\n--- Reducing features for: {feat_method.upper()} ---")

        # t-SNE
        perplexity = min(30, len(X_test) - 1)
        tsne = TSNE(n_components=2, random_state=RANDOM_STATE, perplexity=perplexity, n_iter=1000)
        plot_embedding(tsne.fit_transform(X_test), y_test_labels, f"t-SNE 2D - {feat_method.upper()}")

        # UMAP
        umap_reducer = umap.UMAP(n_components=2, random_state=RANDOM_STATE)
        plot_embedding(umap_reducer.fit_transform(X_test), y_test_labels, f"UMAP 2D - {feat_method.upper()}")

# ==============================================================================
# CHAPTER 5: UNSUPERVISED CLUSTERING
# ==============================================================================
def plot_cm(cm, class_names, title):
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_names, yticklabels=class_names)
    plt.title(title); plt.ylabel('True Label'); plt.xlabel('Predicted Cluster'); plt.show()

def align_clusters_to_labels(cluster_labels, true_labels):
    cm = confusion_matrix(true_labels, cluster_labels)
    row_ind, col_ind = linear_sum_assignment(-cm)
    aligned_labels = np.zeros_like(cluster_labels)
    for i in range(len(col_ind)):
        aligned_labels[cluster_labels == col_ind[i]] = row_ind[i]
    return aligned_labels

def run_gmm_clustering(feature_data, test_df):
    print("--- Chapter 5: Starting Unsupervised Clustering ---")
    y_test_labels = test_df['target'].values
    n_classes = len(np.unique(y_test_labels))
    for feat_method, data in feature_data.items():
        print(f"\n--- GMM Clustering on {feat_method.upper()} features ---")
        X_test = data['X_test']
        if X_test.empty: continue
        gmm = GaussianMixture(n_components=n_classes, random_state=RANDOM_STATE, n_init=5)
        cluster_labels = gmm.fit_predict(X_test)
        aligned_labels = align_clusters_to_labels(cluster_labels, y_test_labels)
        ari = adjusted_rand_score(y_test_labels, cluster_labels)
        accuracy = accuracy_score(y_test_labels, aligned_labels)
        print(f"Adjusted Rand Index (ARI): {ari:.4f}, Aligned Accuracy: {accuracy:.4f}")
        plot_cm(confusion_matrix(y_test_labels, aligned_labels), [f"C{i}" for i in range(n_classes)], f"GMM on {feat_method.upper()}")

# ==============================================================================
# CHAPTER 6: SUPERVISED CLASSIFICATION
# ==============================================================================
def get_models_and_param_grids():
    return {
        "LogisticRegression": {"model": LogisticRegression(random_state=RANDOM_STATE, max_iter=2000, solver='liblinear'), "params": {"C": np.logspace(-2, 2, 10)}},
        "RandomForestClassifier": {"model": RandomForestClassifier(random_state=RANDOM_STATE), "params": {"n_estimators": [50, 100, 200], "max_depth": [5, 10, None]}},
        "SVC": {"model": SVC(random_state=RANDOM_STATE, probability=True), "params": {"C": [0.1, 1, 10], "gamma": [1, 0.1, 0.01], "kernel": ['rbf']}},
        "MultinomialNB": {"model": MultinomialNB(), "params": {"alpha": [0.01, 0.1, 0.5, 1.0]}}
    }

def run_classification_experiments(feature_data, train_df, val_df):
    print("--- Chapter 6: Starting Classification Experiments ---")
    all_results = []
    models_and_grids = get_models_and_param_grids()
    y_train, y_val = train_df['target'].values, val_df['target'].values
    for feat_method, data in feature_data.items():
        print(f"\n===== Classification for {feat_method.upper()} features =====")
        X_train, X_val = data['X_train'], data['X_val']
        for model_name, config in models_and_grids.items():
            print(f"--- Tuning Model: {model_name} ---")
            rs = RandomizedSearchCV(config['model'], config['params'], n_iter=10, cv=3, scoring='accuracy', random_state=RANDOM_STATE, n_jobs=-1)
            rs.fit(X_train, y_train)
            all_results.append({
                'feature_method': feat_method, 'model': model_name,
                'best_cv_score': rs.best_score_, 'validation_accuracy': rs.best_estimator_.score(X_val, y_val),
                'best_params': rs.best_params_
            })
    return pd.DataFrame(all_results)

def plot_performance_grid(results_df):
    performance_pivot = results_df.pivot(index='model', columns='feature_method', values='validation_accuracy')
    plt.figure(figsize=(10, 6))
    sns.heatmap(performance_pivot, annot=True, fmt=".4f", cmap="YlGnBu")
    plt.title("Model Performance Grid (Validation Accuracy)")
    plt.xlabel("Feature Extraction Method"); plt.ylabel("Classifier Model"); plt.show()
    print(performance_pivot)

# ==============================================================================
# CHAPTER 7: FINAL MODEL EVALUATION
# ==============================================================================
def run_final_evaluation(results_df, feature_data, train_df, val_df, test_df, category_names):
    if results_df.empty:
        print("No classification results to evaluate."); return

    print("--- Chapter 7: Final Model Evaluation on Test Set ---")
    best_model_row = results_df.loc[results_df['validation_accuracy'].idxmax()]
    best_feat = best_model_row['feature_method']
    best_model_name = best_model_row['model']
    best_params = best_model_row['best_params']

    print(f"Best combination: {best_model_name} with {best_feat.upper()} features.")

    print("\nRe-training best model on combined train+validation data...")
    X_train_full = pd.concat([feature_data[best_feat]['X_train'], feature_data[best_feat]['X_val']])
    y_train_full = pd.concat([train_df['target'], val_df['target']])

    model_config = get_models_and_param_grids()[best_model_name]
    final_model = model_config['model'].set_params(**best_params)
    final_model.fit(X_train_full, y_train_full)

    print("\nEvaluating on the unseen test set...")
    X_test, y_test = feature_data[best_feat]['X_test'], test_df['target'].values
    y_pred = final_model.predict(X_test)

    print(f"\n--- Final Test Set Performance ---")
    print(f"Test Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=category_names))
    plot_cm(confusion_matrix(y_test, y_pred), category_names, f"Final Test Set CM\n({best_model_name} with {best_feat.upper()})")
