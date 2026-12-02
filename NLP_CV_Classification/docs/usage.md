# Usage Guide

## Running the Full NLP Pipeline

```python
import pandas as pd
from src.nlp_pipeline import (
    preprocess_pipeline,
    feature_extraction_pipeline,
    dataframes_analysis_pipeline,
    unsupervised_clustering_pipeline,
    run_classification_tuning,
    run_final_evaluation,
)
from sklearn.model_selection import train_test_split

# Load data
df = pd.read_csv("data/products.csv")

# Preprocess
processed_df, info = preprocess_pipeline(
    df,
    category_column="product_category_tree",
    description_column="description",
    category_level=0,
)

# Extract features
features_dfs, feat_info = feature_extraction_pipeline(processed_df)

# Analyze
analysis_results = dataframes_analysis_pipeline(features_dfs, processed_df, info)

# Cluster
cluster_results = unsupervised_clustering_pipeline(features_dfs, processed_df, info)

# Classify
train_df, test_df = train_test_split(processed_df, test_size=0.2, random_state=42)
# ... classification workflow
```

## Running the Full CV Pipeline

```python
from src.cv_pipeline.data import load_and_preprocess_data, create_train_val_test_split
from src.cv_pipeline.features import run_feature_extraction_experiments
from src.cv_pipeline.clustering import run_clustering_evaluation
from src.cv_pipeline.visualization import run_analysis_visualization
from src.cv_pipeline.classification import run_classification_tuning

# Load data
df, class_names, _ = load_and_preprocess_data("data.csv", "image", "category")

# Split
train, val, test = create_train_val_test_split(df)

# Extract features
results_df, feature_sets = run_feature_extraction_experiments(
    train, val, "images/", methods=["sift", "orb"], vocab_sizes=[50, 100, 200], aug_config=None,
)

# Visualize
for key, fs in feature_sets.items():
    run_analysis_visualization(fs["X_train"], fs["y_train"], class_names, key, "train")

# Cluster
for key, fs in feature_sets.items():
    run_clustering_evaluation(fs["X_train"], fs["y_train"], class_names, key, "train")

# Classify
for key, fs in feature_sets.items():
    run_classification_tuning(fs["X_train"], fs["y_train"], fs["X_val"], fs["y_val"], key)
```

## Data Augmentation

```python
from src.cv_pipeline.augmentation import get_augmentation_config, show_augmentation_examples

config = get_augmentation_config()
# Display augmentation examples for a specific row
show_augmentation_examples(df.iloc[0], "images/", config)
```
