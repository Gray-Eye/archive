# Architecture

## NLP Pipeline

```
Raw DataFrame
    │
    ▼
preprocess_pipeline()
    │ - Clean text (lower, remove URLs/punct/numbers)
    │ - Tokenize + Lemmatize/Stem
    │ - Encode target (LabelEncoder)
    │ - Generate cleaned_description, processed_text_lemm, processed_text_stem
    ▼
feature_extraction_pipeline()
    │ - BoW (CountVectorizer)
    │ - TF-IDF (TfidfVectorizer)
    │ - Word2Vec (Gensim)
    │ - BERT (Sentence Transformers - all-MiniLM-L6-v2)
    │ - USE (TensorFlow Hub)
    ▼
dataframes_analysis_pipeline()
    │ - t-SNE 2D visualization
    │ - Feature statistics
    ▼
unsupervised_clustering_pipeline()
    │ - KMeans with internal metrics
    │ - ARI/NMI vs true labels
    ▼
classification tuning (RandomizedSearchCV)
    │ - LogisticRegression, RandomForest, XGBoost, SVC, MultinomialNB
    ▼
Final evaluation on test set
```

## CV Pipeline

```
Raw CSV + Image Directory
    │
    ▼
load_and_preprocess_data()
    │ - Parse category tree
    │ - Encode labels
    ▼
create_train_val_test_split()  →  70/15/15 split
    │
    ▼
run_feature_extraction_experiments()
    │ - SIFT/ORB descriptor extraction
    │ - Optional augmentation
    │ - BoVW histogram creation
    │ - TF-IDF weighting
    │ - LogisticRegression evaluation
    ▼
run_analysis_visualization()
    │ - UMAP 2D/3D
    │ - t-SNE 2D/3D
    ▼
run_clustering_evaluation()
    │ - KMeans / GMM
    │ - PCA reduction
    │ - ARI/NMI metrics
    ▼
Classification tuning → Final evaluation
```

## Key Dependencies

| Library | Use |
|---------|-----|
| scikit-learn | Classical ML models, feature extraction, metrics |
| nltk | Tokenization, stopwords, lemmatization |
| gensim | Word2Vec embeddings |
| sentence-transformers | BERT embeddings |
| tensorflow-hub | Universal Sentence Encoder |
| opencv-python | Image I/O, SIFT/ORB |
| albumentations | Image augmentation |
| umap-learn | Dimensionality reduction for visualization |
