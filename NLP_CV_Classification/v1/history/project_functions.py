#################################################################


import os
import pandas as pd
import numpy as np
import cv2
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
import warnings
import re
import random
import albumentations as A

from sklearn.svm import SVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split, RandomizedSearchCV, GridSearchCV
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.mixture import GaussianMixture
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (accuracy_score, adjusted_rand_score, normalized_mutual_info_score,
                             confusion_matrix, classification_report)
from scipy.optimize import linear_sum_assignment

import umap.umap_ as umap
from sklearn.manifold import TSNE

warnings.filterwarnings('ignore')
sns.set_theme(style="whitegrid")

RANDOM_STATE = 42
TARGET_IMG_SIZE = 224

def extract_main_category(category_tree_string):
    """Extracts the top-level category from a category tree string."""
    try:
        main_category_str = re.findall(r'"([^"]*)"', category_tree_string)[0]
        return main_category_str.split('>>')[0].strip()
    except (IndexError, TypeError):
        return "Unknown"

def load_and_preprocess_data(data_file, image_col, category_col):
    """Loads and preprocesses the initial dataset."""
    print("--- Starting Data Preprocessing ---")
    df = pd.read_csv(data_file)
    df_processed = df[[image_col, category_col]].copy()
    df_processed.dropna(inplace=True)
    df_processed['main_category'] = df_processed[category_col].apply(extract_main_category)
    df_processed = df_processed[df_processed['main_category'] != "Unknown"]
    le = LabelEncoder()
    df_processed['target'] = le.fit_transform(df_processed['main_category'])
    final_df = df_processed[['image', 'main_category', 'target']].copy()
    print(f"\nPreprocessing Complete. Found {len(final_df)} valid items across {len(le.classes_)} categories.")
    return final_df, le.classes_, le

def create_train_val_test_split(df, stratify_col, test_size=0.15, val_size=0.15):
    """Splits the dataframe into training, validation, and test sets (e.g., 70/15/15)."""
    train_val_df, test_df = train_test_split(
        df, test_size=test_size, random_state=RANDOM_STATE, stratify=df[stratify_col]
    )
    val_size_adjusted = val_size / (1.0 - test_size)
    train_df, val_df = train_test_split(
        train_val_df, test_size=val_size_adjusted, random_state=RANDOM_STATE, stratify=train_val_df[stratify_col]
    )
    print("Dataset split:")
    print(f"  Training set:   {len(train_df)} samples ({len(train_df)/len(df):.0%})")
    print(f"  Validation set: {len(val_df)} samples ({len(val_df)/len(df):.0%})")
    print(f"  Test set:       {len(test_df)} samples ({len(test_df)/len(df):.0%})")
    return train_df, val_df, test_df

def create_augmentation_pipeline(
    shift_limit=0.0, scale_limit=0.0, rotate_limit=0,
    brightness_limit=0.0, contrast_limit=0.0, p_flip=0.0,
    resize_crop_scale=(0.8, 1.0), resize_crop_ratio=(0.9, 1.1),
    coarse_dropout_max_holes=0, coarse_dropout_max_height=8, coarse_dropout_max_width=8,
    blur_limit=0
):
    """Factory for creating an Albumentations augmentation pipeline."""
    transforms_list = [
        A.ShiftScaleRotate(shift_limit=shift_limit, scale_limit=scale_limit, rotate_limit=rotate_limit, p=0.7),
        A.HorizontalFlip(p=p_flip),
        A.RandomResizedCrop(height=TARGET_IMG_SIZE, width=TARGET_IMG_SIZE, scale=resize_crop_scale, ratio=resize_crop_ratio, p=1.0),
        A.RandomBrightnessContrast(brightness_limit=brightness_limit, contrast_limit=contrast_limit, p=0.5),
    ]
    if coarse_dropout_max_holes > 0:
        transforms_list.append(A.CoarseDropout(max_holes=coarse_dropout_max_holes, max_height=coarse_dropout_max_height, max_width=coarse_dropout_max_width, fill_value=0, p=0.5))
    if blur_limit > 0:
        blur_limit = max(3, blur_limit | 1) # Ensure odd kernel size for blur
        transforms_list.append(A.Blur(blur_limit=blur_limit, p=0.3))
    return A.Compose(transforms_list)

def get_augmentation_config():
    """Returns the specific augmentation configuration requested."""
    return {
        'name': "Strong Geometric + Extreme (N=2)",
        'num_augs_per_image': 2,
        'pipelines': [
            create_augmentation_pipeline(0.2, 0.2, 25, 0.1, 0.1, 0.7, (0.7, 1.0), (0.8, 1.2), 10, 10, 10, 5),
            create_augmentation_pipeline(0.3, 0.3, 45, 0.4, 0.4, 0.8, (0.6, 1.0), (0.7, 1.3), 15, 15, 15, 7)
        ]
    }

def show_augmentation_examples(df_row, image_dir, aug_config):
    """Displays an original image and its augmented versions."""
    img_path = os.path.join(image_dir, df_row['image'])
    original_img = cv2.imread(img_path)

    if original_img is None:
        print(f"Warning: Could not read image at path: {img_path}")
        print("Please check that the IMAGE_DIR path is correct and the file exists.")
        return

    original_img = cv2.cvtColor(original_img, cv2.COLOR_BGR2RGB)

    fig, axes = plt.subplots(1, aug_config['num_augs_per_image'] + 1, figsize=(20, 5))
    axes[0].imshow(original_img)
    axes[0].set_title("Original")
    axes[0].axis('off')

    for i in range(aug_config['num_augs_per_image']):
        pipeline = random.choice(aug_config['pipelines'])
        augmented = pipeline(image=original_img)
        axes[i+1].imshow(augmented['image'], cmap='gray') # Most pipelines will convert to grayscale
        axes[i+1].set_title(f"Augmented {i+1}")
        axes[i+1].axis('off')

    plt.suptitle(f"Category: {df_row['main_category']}", fontsize=16)
    plt.show()

def get_feature_extractor(method='sift'):
    """Returns a SIFT or ORB feature extractor object."""
    if method.lower() == 'sift':
        return cv2.SIFT_create()
    if method.lower() == 'orb':
        return cv2.ORB_create(nfeatures=2000)
    raise ValueError(f"Unknown feature extraction method: {method}")

def extract_descriptors(image_path, extractor, aug_config=None, target_size=TARGET_IMG_SIZE):
    """Extracts descriptors from a single image, with optional augmentation."""
    try:
        img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        if img is None:
            return []
    except Exception as e:
        print(f"Warning: Error reading {image_path}. Error: {e}")
        return []

    # Always process the original image (resized to grayscale)
    processed_original = A.Compose([A.Resize(target_size, target_size), A.ToGray(p=1.0)])(image=img)['image']
    _, des_original = extractor.detectAndCompute(processed_original, None)
    des_list = [des_original] if des_original is not None else []

    # If augmentation is enabled, create augmented versions
    if aug_config:
        for _ in range(aug_config['num_augs_per_image']):
            pipeline = random.choice(aug_config['pipelines'])
            aug_img = pipeline(image=img)['image']
            _, des_aug = extractor.detectAndCompute(aug_img, None)
            if des_aug is not None:
                des_list.append(des_aug)

    return des_list

def create_bovw_histograms(des_list, vocabulary):
    """Creates BoVW feature histograms from a list of descriptors."""
    n_clusters = vocabulary.n_clusters
    histograms = np.zeros((len(des_list), n_clusters), "float32")
    for i, des in enumerate(des_list):
        if des is not None and len(des) > 0:
            words = vocabulary.predict(des)
            hist, _ = np.histogram(words, bins=np.arange(n_clusters + 1))
            histograms[i] = hist
    return histograms

def run_feature_extraction_experiments(train_df, val_df, image_dir, methods, vocab_sizes, aug_config):
    """
    Performs the full BoVW feature extraction pipeline across different parameters,
    evaluates each with a simple classifier, and returns the results and all feature sets.
    """
    results = []
    all_feature_sets = {}

    for method in methods:
        print(f"\n===== Processing Descriptor: {method.upper()} =====")
        extractor = get_feature_extractor(method)

        print("Extracting descriptors from training set (with augmentation)...")
        train_des_list = []
        y_train_aug_list = []

        for _, row in tqdm(train_df.iterrows(), total=len(train_df)):
            image_path = os.path.join(image_dir, row['image'])
            label = row['target']
            descriptors_for_image = extract_descriptors(image_path, extractor, aug_config)

            for des in descriptors_for_image:
                if des is not None and des.shape[0] > 0:
                    train_des_list.append(des)
                    y_train_aug_list.append(label)

        valid_train_descriptors = [d for d in train_des_list if d is not None and d.shape[0] > 0]
        if not valid_train_descriptors:
            raise ValueError(
                "No valid features were extracted from the training images. "
                "Please check image paths and file integrity, or the `extract_descriptors` function."
            )

        all_train_des = np.vstack(valid_train_descriptors)
        y_train_aug = np.array(y_train_aug_list)

        print("Extracting descriptors from validation set (no augmentation)...")
        aligned_val_des_list = []
        aligned_y_val_list = []

        for _, row in tqdm(val_df.iterrows(), total=len(val_df)):
            image_path = os.path.join(image_dir, row['image'])
            label = row['target']
            descriptors_for_image = extract_descriptors(image_path, extractor)

            for des in descriptors_for_image:
                if des is not None and des.shape[0] > 0:
                    aligned_val_des_list.append(des)
                    aligned_y_val_list.append(label)

        if not aligned_val_des_list:
            raise ValueError(
                "No valid features were extracted from the validation images. "
                "Cannot proceed with evaluation for this feature extraction method."
            )

        val_des_list = aligned_val_des_list
        y_val_aligned = np.array(aligned_y_val_list)

        for n_clusters in vocab_sizes:
            key = f"{method}_{n_clusters}"
            print(f"--- Building vocabulary for {key} ({n_clusters} words) ---")

            kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=RANDOM_STATE, batch_size=256, n_init=10).fit(all_train_des)

            X_train_counts = create_bovw_histograms(train_des_list, kmeans)
            X_val_counts = create_bovw_histograms(val_des_list, kmeans)

            if len(X_train_counts) != len(y_train_aug):
                raise ValueError(
                    f"CRITICAL ERROR: Mismatch after training histogram creation. "
                    f"Features: {len(X_train_counts)}, Labels: {len(y_train_aug)}. "
                    "This should not happen if previous logic is correct."
                )
            if len(X_val_counts) != len(y_val_aligned):
                raise ValueError(
                    f"CRITICAL ERROR: Mismatch after validation histogram creation. "
                    f"Features: {len(X_val_counts)}, Labels: {len(y_val_aligned)}. "
                    "This should not happen if previous logic is correct."
                )

            tfidf = TfidfTransformer(sublinear_tf=True).fit(X_train_counts)
            X_train_tfidf = tfidf.transform(X_train_counts).toarray()
            X_val_tfidf = tfidf.transform(X_val_counts).toarray()

            clf = LogisticRegression(random_state=RANDOM_STATE, solver='liblinear', max_iter=1000)
            clf.fit(X_train_tfidf, y_train_aug)
            val_accuracy = clf.score(X_val_tfidf, y_val_aligned)
            print(f"  > Validation Accuracy for {key}: {val_accuracy:.4f}")

            results.append({'Method': method.upper(), 'Vocab Size': n_clusters, 'Val. Accuracy': val_accuracy})
            all_feature_sets[key] = {
                'X_train': X_train_tfidf, 'y_train': y_train_aug,
                'X_val': X_val_tfidf, 'y_val': y_val_aligned,
                'vocabulary': kmeans, 'tfidf': tfidf
            }

    return pd.DataFrame(results), all_feature_sets

def plot_embedding_2d(embedding, labels, class_names, title):
    """Plots a 2D embedding with a clear legend."""
    plt.figure(figsize=(12, 10))
    scatter = plt.scatter(embedding[:, 0], embedding[:, 1], c=labels, cmap='viridis', s=10, alpha=0.7)
    handles, _ = scatter.legend_elements()
    unique_labels = np.unique(labels)
    legend_labels = [class_names[int(label)] for label in unique_labels]
    plt.legend(handles, legend_labels, title="Categories", bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.title(title, fontsize=16)
    plt.xlabel("Component 1")
    plt.ylabel("Component 2")
    plt.grid(True)
    plt.tight_layout(rect=[0, 0, 0.85, 1])
    plt.show()

def plot_embedding_3d(embedding, labels, class_names, title):
    """Plots a 3D embedding with a clear legend."""
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')
    scatter = ax.scatter(embedding[:, 0], embedding[:, 1], embedding[:, 2], c=labels, cmap='viridis', s=10, alpha=0.6)

    handles, _ = scatter.legend_elements()
    unique_labels = np.unique(labels)
    legend_labels = [class_names[int(label)] for label in unique_labels]
    ax.legend(handles, legend_labels, title="Categories", bbox_to_anchor=(1.15, 1), loc='upper right')

    ax.set_title(title, fontsize=16)
    ax.set_xlabel("Component 1")
    ax.set_ylabel("Component 2")
    ax.set_zlabel("Component 3")
    plt.tight_layout()
    plt.show()

def run_analysis_visualization(features, labels, class_names, feature_name, dataset_type):
    """
    Runs UMAP and t-SNE for 2D and 3D visualization of the feature space.
    The dataset_type is used in the plot titles.
    """
    print(f"\n--- Running Visualization on '{feature_name}' ({dataset_type} set) ---")
    n_samples = features.shape[0]

    print("Generating 2D embeddings...")
    title_suffix = f"- {feature_name} ({dataset_type} set)"

    reducer_umap_2d = umap.UMAP(n_components=2, random_state=RANDOM_STATE)
    embedding_umap_2d = reducer_umap_2d.fit_transform(features)
    plot_embedding_2d(embedding_umap_2d, labels, class_names, f"2D UMAP Embedding {title_suffix}")

    perplexity = min(30, n_samples - 1)
    if perplexity > 0:
        tsne_2d = TSNE(n_components=2, random_state=RANDOM_STATE, perplexity=perplexity, n_iter=300)
        embedding_tsne_2d = tsne_2d.fit_transform(features)
        plot_embedding_2d(embedding_tsne_2d, labels, class_names, f"2D t-SNE Embedding {title_suffix}")
    else:
        print("Skipping 2D t-SNE due to insufficient samples.")

    print("\nGenerating 3D embeddings...")
    reducer_umap_3d = umap.UMAP(n_components=3, random_state=RANDOM_STATE)
    embedding_umap_3d = reducer_umap_3d.fit_transform(features)
    plot_embedding_3d(embedding_umap_3d, labels, class_names, f"3D UMAP Embedding {title_suffix}")

    if perplexity > 0:
        tsne_3d = TSNE(n_components=3, random_state=RANDOM_STATE, perplexity=perplexity, n_iter=400)
        embedding_tsne_3d = tsne_3d.fit_transform(features)
        plot_embedding_3d(embedding_tsne_3d, labels, class_names, f"3D t-SNE Embedding {title_suffix}")
    else:
        print("Skipping 3D t-SNE due to insufficient samples.")

def align_clusters_to_labels(cluster_labels, true_labels):
    """Aligns cluster IDs to true labels using the Hungarian algorithm for max accuracy."""
    cm = confusion_matrix(true_labels, cluster_labels)
    row_ind, col_ind = linear_sum_assignment(-cm)

    mapping = {col_ind[i]: row_ind[i] for i in range(len(row_ind))}
    aligned_labels = np.array([mapping.get(c, -1) for c in cluster_labels])
    return aligned_labels

def plot_cm(cm, class_names, title):
    """Plots a confusion matrix."""
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_names, yticklabels=class_names)
    plt.title(title, fontsize=16)
    plt.ylabel('True Label')
    plt.xlabel('Predicted Cluster (Aligned)')
    plt.show()

def run_clustering_evaluation(features, labels, class_names, feature_name, dataset_type, pca_variance_ratios=[0.99, 0.95, 0.5]):
    """
    Runs clustering on full data and on PCA-reduced data for each specified variance ratio.
    """
    print(f"\n--- Running Clustering on '{feature_name}' ({dataset_type} set) ---")

    n_classes = len(class_names)
    all_results = []
    best_result_info = {'score': -1}

    data_spaces_to_test = [('Full', features)]

    print("Applying PCA for specified variance ratios...")
    for ratio in pca_variance_ratios:
        pca = PCA(n_components=ratio, random_state=RANDOM_STATE)
        X_pca = pca.fit_transform(features)
        data_spaces_to_test.append((f'PCA ({ratio:.0%})', X_pca))
        print(f" > PCA ({ratio:.0%}) reduced dimensions from {features.shape[1]} to {X_pca.shape[1]}")

    for space_name, X_data in data_spaces_to_test:
        for model_name, model in [('KMeans', KMeans(n_clusters=n_classes, random_state=RANDOM_STATE, n_init=10)),
                                  ('GMM', GaussianMixture(n_components=n_classes, random_state=RANDOM_STATE, n_init=5))]:

            cluster_labels = model.fit_predict(X_data)
            aligned_labels = align_clusters_to_labels(cluster_labels, labels)
            ari = adjusted_rand_score(labels, cluster_labels)
            nmi = normalized_mutual_info_score(labels, cluster_labels)

            all_results.append({
                'Dataset': dataset_type,
                'Analysis Space': space_name,
                'Dim': X_data.shape[1],
                'Cluster Method': model_name,
                'ARI': ari,
                'NMI': nmi
            })

            if ari > best_result_info['score']:
                best_result_info = {
                    'score': ari,
                    'true_labels': labels,
                    'aligned_labels': aligned_labels,
                    'title': (f"Best Clustering CM: {model_name} on {space_name} space\n"
                              f"({dataset_type} set, ARI: {ari:.3f})")
                }

    print("\nPlotting confusion matrix for the best clustering result found...")
    if best_result_info['score'] > -1:
        cm = confusion_matrix(best_result_info['true_labels'], best_result_info['aligned_labels'])
        plot_cm(cm, class_names, best_result_info['title'])
    else:
        print("Could not generate a best result for CM plot.")

    return pd.DataFrame(all_results)

def get_models_and_param_grids():
    """Defines models and their expanded hyperparameter search spaces."""
    return {
        "LogisticRegression": {
            "model": LogisticRegression(random_state=RANDOM_STATE, max_iter=2000, solver='saga'),
            "params": {
                "C": np.logspace(-2, 2, 5),
                "penalty": ['l1', 'l2']
            }
        },
        "RandomForestClassifier": {
            "model": RandomForestClassifier(random_state=RANDOM_STATE),
            "params": {
                "n_estimators": np.linspace(50, 175, 5, dtype=int),
                "max_depth": np.linspace(1, 12, 12, dtype=int).tolist() + [None],
                "min_samples_split": np.linspace(2, 10, 5, dtype=int),
                "min_samples_leaf": np.linspace(1, 5, 5, dtype=int),
                "max_features": ['sqrt', 'log2', 0.7, 0.9]
            }
        },
        "XGBClassifier": {
            "model": XGBClassifier(random_state=RANDOM_STATE, use_label_encoder=False, eval_metric='mlogloss'),
            "params": {
                "n_estimators": np.linspace(50, 175, 5, dtype=int),
                "max_depth": [3, 5, 7, 9],
                "learning_rate": np.logspace(-2, -0.5, 4),
                "subsample": np.linspace(0.7, 1.0, 4),
                "colsample_bytree": np.linspace(0.7, 1.0, 4)
            }
        },
        "SVC": {
            "model": SVC(random_state=RANDOM_STATE, probability=True),
            "params": {
                "C": np.logspace(-2, 2, 5),
                "gamma": np.logspace(-3, 0, 4),
                "kernel": ['rbf']
            }
        },
        "MultinomialNB": {
            "model": MultinomialNB(),
            "params": {
                "alpha": np.logspace(-3, 1, 5)
            }
        }
    }

def run_classification_tuning(X_train, y_train, X_val, y_val, feature_name):
    """
    Tunes multiple classifiers on the provided training data and evaluates on
    the validation data.
    """
    print("\n" + "---"*20)
    print(f"--- Starting Classification Tuning Run ---")
    print(f"  > Feature Set Used: {feature_name}")
    print(f"  > Training on Augmented Data: {X_train.shape[0]} samples, {X_train.shape[1]} features")
    print(f"  > Evaluating on Initial Data: {X_val.shape[0]} samples")
    print("---"*20)

    all_results = {}
    models_and_grids = get_models_and_param_grids()

    for model_name, config in models_and_grids.items():
        print(f"\n--- Tuning Model: {model_name} ---")
        # MultinomialNB is not suitable for negative values, which PCA might produce.
        # It's also not suitable for non-integer counts, but TF-IDF typically works with it
        # because the alpha parameter handles smoothing.
        if model_name == "MultinomialNB" and np.any(X_train < 0):
            print(f"  Skipping {model_name} because input features contain negative values (e.g., after PCA).")
            continue

        rs = RandomizedSearchCV(config['model'], config['params'], n_iter=30, cv=3, scoring='accuracy',
                                random_state=RANDOM_STATE, n_jobs=-1, verbose=1)
        rs.fit(X_train, y_train)

        val_score = rs.best_estimator_.score(X_val, y_val)
        print(f"  > Best Cross-Validation Score: {rs.best_score_:.4f}")
        print(f"  > Score on Validation Set: {val_score:.4f}")

        all_results[model_name] = {
            'search_results': rs,
            'best_cv_score': rs.best_score_,
            'validation_accuracy': val_score,
            'best_params': rs.best_params_
        }
    return all_results

def plot_tuning_results(search_results, model_name):
    """Visualizes hyperparameter tuning results with box plots."""
    results_df = pd.DataFrame(search_results.cv_results_)
    param_cols = [col for col in results_df.columns if col.startswith('param_')]

    n_params = len(param_cols)
    if n_params == 0:
        print("No parameters found to plot in search_results.")
        return

    n_rows = max(1, (n_params + 1) // 2)
    fig, axes = plt.subplots(n_rows, 2 if n_params > 1 else 1,
                             figsize=(6 * (2 if n_params > 1 else 1), 4 * n_rows), sharey=True)

    # Flatten axes if there are multiple rows/cols, or ensure it's iterable if single subplot
    axes = axes.flatten() if n_params > 1 else [axes]

    fig.suptitle(f'Hyperparameter Tuning for {model_name}', fontsize=16, y=1.02)

    for i, param in enumerate(param_cols):
        if i >= len(axes): continue # Safety break

        param_name_clean = param.replace("param_", "")
        results_df[param + '_str'] = results_df[param].apply(lambda x: str(x) if not isinstance(x, (list, tuple, np.ndarray)) else str(tuple(x)))

        try:
            order = sorted(results_df[param].unique(), key=lambda x: float(x) if x is not None else float('-inf'))
            order_str = [str(item) for item in order]
        except (ValueError, TypeError):
            order_str = sorted(results_df[param + '_str'].unique())

        sns.boxplot(x=param + '_str', y='mean_test_score', data=results_df, ax=axes[i], order=order_str)
        axes[i].set_title(f'Score vs {param_name_clean}')
        axes[i].tick_params(axis='x', rotation=45)
        axes[i].set_xlabel(param_name_clean)
        axes[i].set_ylabel('Mean CV Score (Accuracy)')

    for j in range(i + 1, len(axes)): # Hide any unused subplots
        if j < len(axes):
             fig.delaxes(axes[j])

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()

def run_svc_grid_search(X_train, y_train, X_val, y_val, svc_param_grid):
    """
    Performs an exhaustive GridSearchCV for an SVC model to find optimal hyperparameters.
    """
    print("\n" + "---"*20)
    print("--- Starting SVC Fine-Tuning Run (GridSearchCV) ---")
    print(f"  > Training on {X_train.shape[0]} samples, evaluating on {X_val.shape[0]} samples.")
    print("---"*20)

    svc = SVC(probability=True, random_state=RANDOM_STATE)

    grid_search = GridSearchCV(
        estimator=svc,
        param_grid=svc_param_grid,
        scoring='accuracy',
        cv=3,
        n_jobs=-1,
        verbose=2
    )
    grid_search.fit(X_train, y_train)

    val_score = grid_search.best_estimator_.score(X_val, y_val)

    print("\n--- SVC Fine-Tuning Results ---")
    print(f"  > Best Cross-Validation Score: {grid_search.best_score_:.4f}")
    print(f"  > Best Hyperparameters Found: {grid_search.best_params_}")
    print(f"  > Final Score on Validation Set: {val_score:.4f}")

    return grid_search

def run_final_evaluation(best_model_name, tuning_results,
                         X_train, y_train, X_val, y_val, X_test, y_test,
                         class_names):
    """Retrains the best model on all training data and evaluates on the test set."""
    print(f"\n--- Final Evaluation of Best Model: {best_model_name} ---")

    X_train_full = np.vstack([X_train, X_val])
    y_train_full = np.concatenate([y_train, y_val])

    # Get the best model and its params
    if best_model_name == 'SVC_fine_tuned' and 'chapter_7' in tuning_results:
        # If SVC was fine-tuned, use its specific best estimator
        final_model = tuning_results['chapter_7']['grid_search_object'].best_estimator_
    else:
        # Otherwise, use the best params from the RandomizedSearchCV
        best_params = tuning_results['chapter_6']['tuning_results'][best_model_name]['best_params']
        base_model = get_models_and_param_grids()[best_model_name]['model']
        final_model = base_model.set_params(**best_params)

    print("Re-training on combined augmented train + validation data...")
    final_model.fit(X_train_full, y_train_full)

    print("\nEvaluating on the unseen test set...")
    y_pred = final_model.predict(X_test)

    print("\n--- Final Test Set Performance ---")
    print(f"Test Accuracy: {accuracy_score(y_test, y_pred):.4f}\n")
    print("Classification Report:")
    print(classification_report(y_test, y_pred, target_names=class_names))

    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_names, yticklabels=class_names)
    plt.title(f"Final Test Set Confusion Matrix\n({best_model_name})")
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.show()

    return final_model
