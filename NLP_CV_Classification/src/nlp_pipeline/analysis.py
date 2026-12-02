from typing import Any

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.manifold import TSNE


def analyze_feature_dataframe(feature_df: pd.DataFrame, name: str) -> dict[str, Any]:
    print(f"\n--- Analyzing Feature DataFrame: {name} ---")
    stats: dict[str, Any] = {}
    if feature_df.empty:
        return stats
    stats.update(
        name=name, shape=feature_df.shape, index_name=feature_df.index.name,
        num_features=feature_df.shape[1], num_samples=feature_df.shape[0],
    )
    print(f"  Shape: {feature_df.shape}")
    nan_count = int(feature_df.isnull().sum().sum())
    stats["nan_count"] = nan_count
    if feature_df.shape[1] > 0:
        stats["mean_of_features"] = float(feature_df.values.mean())
        stats["std_of_features"] = float(feature_df.values.std())
        stats["min_of_features"] = float(feature_df.values.min())
        stats["max_of_features"] = float(feature_df.values.max())
    if "BoW" in name or "TF-IDF" in name:
        total = feature_df.shape[0] * feature_df.shape[1]
        if total > 0:
            zero_count = int((feature_df == 0).sum().sum())
            stats["sparsity_ratio"] = zero_count / total
            nz_per_doc = (feature_df != 0).sum(axis=1)
            stats["avg_non_zero_features_per_doc"] = float(nz_per_doc.mean())
    return stats


def plot_tsne_2d(
    feature_df: pd.DataFrame, target_labels: pd.Series,
    category_names: list[str], feature_set_name: str, n_components: int = 2,
) -> None:
    if feature_df.empty or feature_df.shape[0] < 2:
        return
    n_samples = feature_df.shape[0]
    perplexity = min(30, n_samples - 1)
    if perplexity < 5:
        return
    aligned = target_labels.loc[feature_df.index]
    tsne = TSNE(n_components=n_components, random_state=42, perplexity=perplexity, n_iter=300)
    try:
        reduced = tsne.fit_transform(feature_df)
    except ValueError:
        return
    fig = plt.figure(figsize=(20, 20))
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94])
    sns.scatterplot(
        x=reduced[:, 0], y=reduced[:, 1], hue=aligned,
        palette=sns.color_palette("viridis", n_colors=len(category_names)),
        alpha=0.7, s=100, ax=ax,
    )
    ax.set_title(f"t-SNE Projection of {feature_set_name} Features", fontsize=24)
    ax.set_aspect("equal", adjustable="box")
    colors = sns.color_palette("viridis", n_colors=len(category_names))
    for label in sorted(aligned.unique()):
        pts = reduced[aligned == label]
        if len(pts) > 0:
            name = category_names[label] if label < len(category_names) else str(label)
            color = colors[label % len(colors)]
            ax.text(
                pts[:, 0].mean(), pts[:, 1].mean(), name, color="white",
                fontsize=16, weight="bold", ha="center", va="center",
                bbox=dict(facecolor=color, alpha=0.7, edgecolor="none", boxstyle="round,pad=0.4"),
                path_effects=[pe.Stroke(linewidth=3, foreground="black"), pe.Normal()],
            )
    plt.show()


def dataframes_analysis_pipeline(
    features_dataframes: dict[str, pd.DataFrame],
    processed_df: pd.DataFrame, processing_info: dict[str, Any],
) -> dict[str, Any]:
    print("\n\n===== DATAFRAMES ANALYSIS =====")
    if not features_dataframes:
        return {}
    target_labels = processed_df.set_index("uniq_id")["target"]
    category_names = processing_info.get("category_names", [])
    results: dict[str, Any] = {}
    for name, df in features_dataframes.items():
        if not df.empty:
            stats = analyze_feature_dataframe(df, name)
            results[name] = stats
            if not target_labels.empty and df.index.isin(target_labels.index).all():
                plot_tsne_2d(df, target_labels, category_names, name)
    return results
