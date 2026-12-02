import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, confusion_matrix
from sklearn.mixture import GaussianMixture
from scipy.optimize import linear_sum_assignment

from .visualization import plot_cm

RANDOM_STATE = 42


def align_clusters_to_labels(cluster_labels: np.ndarray, true_labels: np.ndarray) -> np.ndarray:
    cm = confusion_matrix(true_labels, cluster_labels)
    row_ind, col_ind = linear_sum_assignment(-cm)
    mapping = {col_ind[i]: row_ind[i] for i in range(len(row_ind))}
    return np.array([mapping.get(c, -1) for c in cluster_labels])


def run_clustering_evaluation(
    features: np.ndarray, labels: np.ndarray, class_names: list[str],
    feature_name: str, dataset_type: str, pca_variance_ratios: list[float] | None = None,
) -> pd.DataFrame:
    if pca_variance_ratios is None:
        pca_variance_ratios = [0.99, 0.95, 0.5]
    print(f"\n--- Clustering: {feature_name} ({dataset_type}) ---")
    n_classes = len(class_names)
    all_results = []
    best = {"score": -1.0}
    spaces: list[tuple[str, np.ndarray]] = [("Full", features)]
    for ratio in pca_variance_ratios:
        pca = PCA(n_components=ratio, random_state=RANDOM_STATE)
        X_pca = pca.fit_transform(features)
        spaces.append((f"PCA ({ratio:.0%})", X_pca))
    for space_name, X_data in spaces:
        for model_name, model in [
            ("KMeans", KMeans(n_clusters=n_classes, random_state=RANDOM_STATE, n_init=10)),
            ("GMM", GaussianMixture(n_components=n_classes, random_state=RANDOM_STATE, n_init=5)),
        ]:
            cluster_labels = model.fit_predict(X_data)
            aligned = align_clusters_to_labels(cluster_labels, labels)
            ari = adjusted_rand_score(labels, cluster_labels)
            nmi = normalized_mutual_info_score(labels, cluster_labels)
            all_results.append({
                "Dataset": dataset_type, "Analysis Space": space_name,
                "Dim": X_data.shape[1], "Cluster Method": model_name, "ARI": ari, "NMI": nmi,
            })
            if ari > best["score"]:
                best = {
                    "score": ari, "title": f"Best CM: {model_name} on {space_name} ({dataset_type}, ARI: {ari:.3f})",
                    "true_labels": labels, "aligned_labels": aligned,
                }
    if best["score"] > -1:
        cm = confusion_matrix(best["true_labels"], best["aligned_labels"])
        plot_cm(cm, class_names, best["title"])
    return pd.DataFrame(all_results)
