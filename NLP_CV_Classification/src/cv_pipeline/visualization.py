import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.manifold import TSNE
import umap

from .data import RANDOM_STATE


def plot_embedding_2d(embedding: np.ndarray, labels: np.ndarray, class_names: list[str], title: str) -> None:
    plt.figure(figsize=(12, 10))
    scatter = plt.scatter(embedding[:, 0], embedding[:, 1], c=labels, cmap="viridis", s=10, alpha=0.7)
    handles, _ = scatter.legend_elements()
    plt.legend(handles, [class_names[int(l)] for l in np.unique(labels)], title="Categories", bbox_to_anchor=(1.05, 1))
    plt.title(title); plt.grid(True); plt.tight_layout(); plt.show()


def plot_embedding_3d(embedding: np.ndarray, labels: np.ndarray, class_names: list[str], title: str) -> None:
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection="3d")
    scatter = ax.scatter(embedding[:, 0], embedding[:, 1], embedding[:, 2], c=labels, cmap="viridis", s=10, alpha=0.6)
    plt.legend(scatter.legend_elements()[0], [class_names[int(l)] for l in np.unique(labels)], title="Categories")
    ax.set_title(title); plt.tight_layout(); plt.show()


def plot_cm(cm: np.ndarray, class_names: list[str], title: str) -> None:
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=class_names, yticklabels=class_names)
    plt.title(title); plt.ylabel("True"); plt.xlabel("Predicted"); plt.show()


def plot_tuning_results(search_results, model_name: str) -> None:
    results_df = pd.DataFrame(search_results.cv_results_)
    param_cols = [c for c in results_df.columns if c.startswith("param_")]
    if not param_cols:
        return
    n_params = len(param_cols)
    n_rows = max(1, (n_params + 1) // 2)
    fig, axes = plt.subplots(n_rows, 2 if n_params > 1 else 1, figsize=(12, 4 * n_rows), sharey=True)
    axes_list = axes.flatten() if n_params > 1 else [axes]
    fig.suptitle(f"Tuning: {model_name}")
    for i, param in enumerate(param_cols):
        if i >= len(axes_list):
            break
        name = param.replace("param_", "")
        results_df[param + "_str"] = results_df[param].apply(
            lambda x: str(x) if not isinstance(x, (list, tuple, np.ndarray)) else str(tuple(x))
        )
        sns.boxplot(x=param + "_str", y="mean_test_score", data=results_df, ax=axes_list[i])
        axes_list[i].set_title(f"Score vs {name}"); axes_list[i].tick_params(axis="x", rotation=45)
    for j in range(i + 1, len(axes_list)):
        fig.delaxes(axes_list[j])
    plt.tight_layout(); plt.show()


def run_analysis_visualization(
    features: np.ndarray, labels: np.ndarray, class_names: list[str],
    feature_name: str, dataset_type: str,
) -> None:
    print(f"\n--- Viz: {feature_name} ({dataset_type}) ---")
    n_samples = features.shape[0]
    suffix = f"- {feature_name} ({dataset_type})"
    reducer = umap.UMAP(n_components=2, random_state=RANDOM_STATE)
    plot_embedding_2d(reducer.fit_transform(features), labels, class_names, f"2D UMAP {suffix}")
    perplexity = min(30, n_samples - 1)
    if perplexity > 0:
        tsne = TSNE(n_components=2, random_state=RANDOM_STATE, perplexity=perplexity, n_iter=300)
        plot_embedding_2d(tsne.fit_transform(features), labels, class_names, f"2D t-SNE {suffix}")
    reducer_3d = umap.UMAP(n_components=3, random_state=RANDOM_STATE)
    plot_embedding_3d(reducer_3d.fit_transform(features), labels, class_names, f"3D UMAP {suffix}")
    if perplexity > 0:
        tsne_3d = TSNE(n_components=3, random_state=RANDOM_STATE, perplexity=perplexity, n_iter=400)
        plot_embedding_3d(tsne_3d.fit_transform(features), labels, class_names, f"3D t-SNE {suffix}")
