# NLP & CV Classification

Hybrid NLP and Computer Vision pipeline for product classification from text descriptions and images.

## Overview

This project implements two parallel classification pipelines:

| Pipeline | Input | Techniques |
|----------|-------|------------|
| **NLP** | Product text descriptions | BoW, TF-IDF, Word2Vec, BERT, USE embeddings + ML classifiers |
| **CV** | Product images | SIFT/ORB features, BoVW, augmentation (Albumentations) + clustering/classification |

## Architecture

```
src/
├── nlp_pipeline/        # Text-based classification pipeline
│   ├── preprocessing.py # Text cleaning, tokenization, lemmatization
│   ├── features.py      # BoW, TF-IDF, Word2Vec, BERT, USE extraction
│   ├── analysis.py      # DataFrame analysis, t-SNE visualization
│   ├── clustering.py    # Unsupervised clustering (KMeans, metrics)
│   └── classification.py # Supervised classification (RF, SVC, XGBoost, etc.)
├── cv_pipeline/         # Image-based classification pipeline
│   ├── data.py          # Data loading and splitting
│   ├── augmentation.py  # Albumentations augmentation pipeline
│   ├── features.py      # SIFT/ORB descriptor extraction, BoVW
│   ├── clustering.py    # KMeans/GMM clustering evaluation
│   ├── classification.py # Classifier tuning and evaluation
│   └── visualization.py # UMAP and t-SNE embedding visualization
└── data/
    └── extract_products.py  # Product data extraction from Edamam API
```

## Setup

```bash
pip install -r requirements.txt
```

Set environment variables for data extraction:

```bash
export EDAMAM_APP_ID="your_app_id"
export EDAMAM_APP_KEY="your_app_key"
```

## Usage

### NLP Pipeline

```python
from src.nlp_pipeline import preprocess_pipeline, feature_extraction_pipeline

processed_df, info = preprocess_pipeline(df, "category_tree", "description")
features_dfs, feat_info = feature_extraction_pipeline(processed_df)
```

### CV Pipeline

```python
from src.cv_pipeline.data import load_and_preprocess_data, create_train_val_test_split
from src.cv_pipeline.features import run_feature_extraction_experiments

df, class_names, _ = load_and_preprocess_data("data.csv", "image", "category")
train, val, test = create_train_val_test_split(df)
results_df, feature_sets = run_feature_extraction_experiments(train, val, "images/", ["sift"], [50, 100], None)
```

## Data Extraction

```bash
python -c "from src.data import extract_and_save_products; extract_and_save_products(10, 'products.csv')"
```

## Running Tests

```bash
pip install pytest
pytest tests/
```

## Original Notebooks

Archived in `v1/history/`:
- `0_Rooman_Guillaume_DATA_AUGMENTATION_TESTS.ipynb` — Augmentation experiments
- `1_Notebook.ipynb` — Main analysis notebook
