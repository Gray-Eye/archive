from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn import metrics
from sklearn.cluster import KMeans
from sklearn.manifold import TSNE


def kmeans_evaluation_metrics_plot(
    data_matrix: pd.DataFrame | np.ndarray, k_range: range,
    random_state: int = 42, n_init: str | int = "auto", dataset_name: str = "features",
) -> None:
    if isinstance(data_matrix, pd.DataFrame):
        data_matrix = data_matrix.values
    if data_matrix.shape[0] < 2:
        return
    k_values = sorted(k_range)
    inertia, sil, ch, db = [], [], [], []
    for k in k_values:
        if k < 1 or k > data_matrix.shape[0]:
            inertia.append(np.nan); sil.append(np.nan); ch.append(np.nan); db.append(np.nan)
            continue
        try:
            km = KMeans(n_clusters=k, random_state=random_state, n_init=n_init, algorithm="lloyd")
            km.fit(data_matrix)
            inertia.append(km.inertia_)
            if k > 1 and len(np.unique(km.labels_)) > 1:
                sil.append(metrics.silhouette_score(data_matrix, km.labels_))
                ch.append(metrics.calinski_harabasz_score(data_matrix, km.labels_))
                db.append(metrics.davies_bouldin_score(data_matrix, km.labels_))
            else:
                sil.append(np.nan); ch.append(np.nan); db.append(np.nan)
        except Exception:
            inertia.append(np.nan); sil.append(np.nan); ch.append(np.nan); db.append(np.nan)
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle(f"K-Means Clustering Metrics for {dataset_name}")
    plots = [
        (inertia, "Inertia (Elbow Method)", "Inertia"),
        (sil, "Silhouette Score", "Silhouette Score"),
        (ch, "Calinski-Harabasz Score", "CH Score"),
        (db, "Davies-Bouldin Score (lower is better)", "DB Score"),
    ]
    for i, (scores, title, ylabel) in enumerate(plots):
        ax = axes[i // 2, i % 2]
        ax.plot(k_values, scores, marker="o")
        ax.set_title(title); ax.set_xlabel("k"); ax.set_ylabel(ylabel)
        ax.set_xticks(k_values)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.show()


def _plot_tsne_2d_cluster(
    feature_df: pd.DataFrame, target_labels: pd.Series,
    category_names: list[str], feature_set_name: str,
    n_components: int = 2, cluster_labels: np.ndarray | None = None,
) -> None:
    if feature_df.empty or feature_df.shape[0] < 2:
        return
    perplexity = min(30, feature_df.shape[0] - 1)
    if perplexity <= 0:
        return
    aligned = target_labels.loc[feature_df.index]
    tsne = TSNE(n_components=n_components, random_state=42, perplexity=perplexity, n_iter=300)
    try:
        reduced = tsne.fit_transform(feature_df.values)
    except ValueError:
        return
    n_plots = 2 if cluster_labels is not None else 1
    fig, axes = plt.subplots(1, n_plots, figsize=(6 * n_plots, 6))
    if n_plots == 1:
        axes = [axes]
    sns.scatterplot(
        x=reduced[:, 0], y=reduced[:, 1], hue=aligned,
        palette=sns.color_palette("viridis", n_colors=len(category_names)),
        alpha=0.7, ax=axes[0],
    )
    axes[0].set_aspect("equal", adjustable="box")
    axes[0].set_title(f"True Categories ({feature_set_name})")
    if n_plots == 2 and cluster_labels is not None:
        sns.scatterplot(
            x=reduced[:, 0], y=reduced[:, 1], hue=cluster_labels,
            palette=sns.color_palette("viridis", n_colors=len(np.unique(cluster_labels))),
            alpha=0.7, ax=axes[1],
        )
        axes[1].set_aspect("equal", adjustable="box")
        axes[1].set_title(f"K-Means Clusters ({feature_set_name})")
    plt.suptitle(f"t-SNE Projection of {feature_set_name} Features")
    plt.tight_layout()
    plt.show()


def perform_kmeans_and_evaluate(
    feature_df: pd.DataFrame, true_labels: pd.Series,
    category_names: list[str], feature_set_name: str, n_true_categories: int,
    random_state: int = 42, n_init: str | int = "auto",
) -> dict[str, float]:
    print(f"\n--- K-Means for {feature_set_name} (k={n_true_categories}) ---")
    if feature_df.empty or feature_df.shape[0] < n_true_categories or n_true_categories < 2:
        return {}
    aligned = true_labels.loc[feature_df.index]
    try:
        kmeans = KMeans(n_clusters=n_true_categories, random_state=random_state, n_init=n_init, algorithm="lloyd")
        cluster_labels = kmeans.fit_predict(feature_df.values)
    except Exception as e:
        print(f"  KMeans error: {e}")
        return {}
    ari = metrics.adjusted_rand_score(aligned, cluster_labels)
    nmi = metrics.normalized_mutual_info_score(aligned, cluster_labels)
    print(f"  ARI: {ari:.4f}, NMI: {nmi:.4f}")
    _plot_tsne_2d_cluster(feature_df, aligned, category_names, feature_set_name, cluster_labels=cluster_labels)
    return {"ARI": ari, "NMI": nmi}


def unsupervised_clustering_pipeline(
    features_dataframes: dict[str, pd.DataFrame],
    processed_df: pd.DataFrame, processing_info: dict[str, Any],
    k_range_for_exploration: range = range(2, 10),
    random_state: int = 42, n_init: str | int = "auto",
) -> dict[str, dict[str, float]]:
    print("\n\n===== UNSUPERVISED CLUSTERING =====")
    results: dict[str, dict[str, float]] = {}
    if not features_dataframes:
        return results
    target_labels = processed_df.set_index("uniq_id")["target"]
    category_names = processing_info.get("category_names", [])
    n_categories = processing_info.get("unique_categories_count", 0)
    for name, df in features_dataframes.items():
        if not df.empty:
            kmeans_evaluation_metrics_plot(df, k_range_for_exploration, dataset_name=name)
            eval_result = perform_kmeans_and_evaluate(
                df, target_labels, category_names, name, n_categories,
                random_state=random_state, n_init=n_init,
            )
            if eval_result:
                results[name] = eval_result
    return results
