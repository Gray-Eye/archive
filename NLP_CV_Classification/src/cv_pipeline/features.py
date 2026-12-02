import os

import albumentations as A
import cv2
import numpy as np
import pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from tqdm import tqdm

from .augmentation import TARGET_IMG_SIZE

RANDOM_STATE = 42


def get_feature_extractor(method: str = "sift"):
    if method.lower() == "sift":
        return cv2.SIFT_create()
    if method.lower() == "orb":
        return cv2.ORB_create(nfeatures=2000)
    raise ValueError(f"Unknown method: {method}")


def extract_descriptors(
    image_path: str, extractor, aug_config: dict | None = None,
    target_size: int = TARGET_IMG_SIZE,
) -> list[np.ndarray]:
    img = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if img is None:
        return []
    processed = A.Compose([A.Resize(target_size, target_size), A.ToGray(p=1.0)])(image=img)["image"]
    _, des_original = extractor.detectAndCompute(processed, None)
    des_list = [des_original] if des_original is not None else []
    if aug_config:
        for _ in range(aug_config["num_augs_per_image"]):
            pipeline = random.choice(aug_config["pipelines"])
            aug_img = pipeline(image=img)["image"]
            _, des_aug = extractor.detectAndCompute(aug_img, None)
            if des_aug is not None:
                des_list.append(des_aug)
    return des_list


def create_bovw_histograms(des_list: list[np.ndarray], vocabulary: MiniBatchKMeans) -> np.ndarray:
    n_clusters = vocabulary.n_clusters
    histograms = np.zeros((len(des_list), n_clusters), dtype=np.float32)
    for i, des in enumerate(des_list):
        if des is not None and len(des) > 0:
            words = vocabulary.predict(des)
            hist, _ = np.histogram(words, bins=np.arange(n_clusters + 1))
            histograms[i] = hist
    return histograms


def run_feature_extraction_experiments(
    train_df: pd.DataFrame, val_df: pd.DataFrame, image_dir: str,
    methods: list[str], vocab_sizes: list[int], aug_config: dict | None,
) -> tuple[pd.DataFrame, dict]:
    results_list = []
    all_feature_sets: dict = {}
    for method in methods:
        print(f"\n===== {method.upper()} =====")
        extractor = get_feature_extractor(method)
        train_des_list, y_train_aug = [], []
        for _, row in tqdm(train_df.iterrows(), total=len(train_df)):
            path = os.path.join(image_dir, row["image"])
            descriptors = extract_descriptors(path, extractor, aug_config)
            for des in descriptors:
                if des is not None and des.shape[0] > 0:
                    train_des_list.append(des)
                    y_train_aug.append(row["target"])
        valid = [d for d in train_des_list if d is not None and d.shape[0] > 0]
        if not valid:
            raise ValueError(f"No valid features from {method}")
        all_train_des = np.vstack(valid)
        y_train_aug = np.array(y_train_aug)
        val_des_list, y_val_aligned = [], []
        for _, row in tqdm(val_df.iterrows(), total=len(val_df)):
            path = os.path.join(image_dir, row["image"])
            descriptors = extract_descriptors(path, extractor)
            for des in descriptors:
                if des is not None and des.shape[0] > 0:
                    val_des_list.append(des)
                    y_val_aligned.append(row["target"])
        if not val_des_list:
            raise ValueError(f"No valid val features from {method}")
        y_val_aligned = np.array(y_val_aligned)
        for n_clusters in vocab_sizes:
            key = f"{method}_{n_clusters}"
            kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=RANDOM_STATE, batch_size=256, n_init=10).fit(all_train_des)
            X_train_counts = create_bovw_histograms(train_des_list, kmeans)
            X_val_counts = create_bovw_histograms(val_des_list, kmeans)
            tfidf = TfidfTransformer(sublinear_tf=True).fit(X_train_counts)
            X_train_tfidf = tfidf.transform(X_train_counts).toarray()
            X_val_tfidf = tfidf.transform(X_val_counts).toarray()
            clf = LogisticRegression(random_state=RANDOM_STATE, solver="liblinear", max_iter=1000)
            clf.fit(X_train_tfidf, y_train_aug)
            val_acc = clf.score(X_val_tfidf, y_val_aligned)
            print(f"  {key} val acc: {val_acc:.4f}")
            results_list.append({"Method": method.upper(), "Vocab Size": n_clusters, "Val. Accuracy": val_acc})
            all_feature_sets[key] = {
                "X_train": X_train_tfidf, "y_train": y_train_aug,
                "X_val": X_val_tfidf, "y_val": y_val_aligned,
                "vocabulary": kmeans, "tfidf": tfidf,
            }
    return pd.DataFrame(results_list), all_feature_sets
