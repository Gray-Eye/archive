from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.base import BaseEstimator
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from xgboost import XGBClassifier

RANDOM_STATE = 42


def get_models_and_param_grids() -> dict[str, dict[str, Any]]:
    return {
        "LogisticRegression": {
            "model": LogisticRegression(random_state=RANDOM_STATE, max_iter=2000, solver="saga"),
            "params": {"C": np.logspace(-2, 2, 5).tolist(), "penalty": ["l1", "l2"]},
        },
        "RandomForestClassifier": {
            "model": RandomForestClassifier(random_state=RANDOM_STATE),
            "params": {
                "n_estimators": np.linspace(50, 175, 5, dtype=int).tolist(),
                "max_depth": np.linspace(1, 12, 12, dtype=int).tolist() + [None],
                "min_samples_split": np.linspace(2, 10, 5, dtype=int).tolist(),
                "min_samples_leaf": np.linspace(1, 5, 5, dtype=int).tolist(),
                "max_features": ["sqrt", "log2", 0.7, 0.9],
            },
        },
        "XGBClassifier": {
            "model": XGBClassifier(random_state=RANDOM_STATE, use_label_encoder=False, eval_metric="mlogloss"),
            "params": {
                "n_estimators": np.linspace(50, 175, 5, dtype=int).tolist(),
                "max_depth": [3, 5, 7, 9],
                "learning_rate": np.logspace(-2, -0.5, 4).tolist(),
                "subsample": np.linspace(0.7, 1.0, 4).tolist(),
                "colsample_bytree": np.linspace(0.7, 1.0, 4).tolist(),
            },
        },
        "SVC": {
            "model": SVC(random_state=RANDOM_STATE, probability=True),
            "params": {"C": np.logspace(-2, 2, 5).tolist(), "gamma": np.logspace(-3, 0, 4).tolist(), "kernel": ["rbf"]},
        },
        "MultinomialNB": {
            "model": MultinomialNB(),
            "params": {"alpha": np.logspace(-3, 1, 5).tolist()},
        },
    }


def run_classification_tuning(
    X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray, y_val: np.ndarray, feature_name: str,
) -> dict[str, Any]:
    print(f"\n--- Classification Tuning: {feature_name} ---")
    print(f"  Train: {X_train.shape}, Val: {X_val.shape}")
    all_results: dict[str, Any] = {}
    models_and_grids = get_models_and_param_grids()
    for model_name, config in models_and_grids.items():
        if model_name == "MultinomialNB" and np.any(X_train < 0):
            print(f"  Skipping {model_name}: negative values in input")
            continue
        print(f"\n  Tuning: {model_name}")
        rs = RandomizedSearchCV(config["model"], config["params"], n_iter=30, cv=3,
                                scoring="accuracy", random_state=RANDOM_STATE, n_jobs=-1, verbose=0)
        rs.fit(X_train, y_train)
        val_score = rs.best_estimator_.score(X_val, y_val)
        all_results[model_name] = {
            "search_results": rs, "best_cv_score": rs.best_score_,
            "validation_accuracy": val_score, "best_params": rs.best_params_,
        }
        print(f"    CV: {rs.best_score_:.4f}, Val: {val_score:.4f}")
    return all_results


def _plot_tuning_results(search_results: RandomizedSearchCV, model_name: str) -> None:
    results_df = pd.DataFrame(search_results.cv_results_)
    param_cols = [c for c in results_df.columns if c.startswith("param_")]
    if not param_cols:
        return
    n_rows = max(1, (len(param_cols) + 1) // 2)
    fig, axes = plt.subplots(n_rows, 2 if len(param_cols) > 1 else 1,
                             figsize=(12, 4 * n_rows), sharey=True)
    axes_list = axes.flatten() if len(param_cols) > 1 else [axes]
    fig.suptitle(f"Hyperparameter Tuning for {model_name}")
    for i, param in enumerate(param_cols):
        if i >= len(axes_list):
            break
        name = param.replace("param_", "")
        results_df[param + "_str"] = results_df[param].apply(
            lambda x: str(x) if not isinstance(x, (list, tuple, np.ndarray)) else str(tuple(x))
        )
        sns.boxplot(x=param + "_str", y="mean_test_score", data=results_df, ax=axes_list[i])
        axes_list[i].set_title(f"Score vs {name}")
        axes_list[i].tick_params(axis="x", rotation=45)
    for j in range(i + 1, len(axes_list)):
        fig.delaxes(axes_list[j])
    plt.tight_layout()
    plt.show()


def run_svc_grid_search(
    X_train: np.ndarray, y_train: np.ndarray,
    X_val: np.ndarray, y_val: np.ndarray, svc_param_grid: dict[str, list],
) -> GridSearchCV:
    print("\n--- SVC GridSearchCV ---")
    svc = SVC(probability=True, random_state=RANDOM_STATE)
    grid_search = GridSearchCV(svc, svc_param_grid, scoring="accuracy", cv=3, n_jobs=-1, verbose=0)
    grid_search.fit(X_train, y_train)
    val_score = grid_search.best_estimator_.score(X_val, y_val)
    print(f"  Best CV: {grid_search.best_score_:.4f}, Val: {val_score:.4f}")
    print(f"  Best params: {grid_search.best_params_}")
    return grid_search


def run_final_evaluation(
    best_model_name: str, tuning_results: dict[str, Any],
    X_train: np.ndarray, y_train: np.ndarray,
    X_val: np.ndarray, y_val: np.ndarray,
    X_test: np.ndarray, y_test: np.ndarray, class_names: list[str],
) -> BaseEstimator:
    print(f"\n--- Final Evaluation: {best_model_name} ---")
    X_full = np.vstack([X_train, X_val])
    y_full = np.concatenate([y_train, y_val])
    if best_model_name == "SVC_fine_tuned" and "chapter_7" in tuning_results:
        final_model = tuning_results["chapter_7"]["grid_search_object"].best_estimator_
    else:
        best_params = tuning_results["chapter_6"]["tuning_results"][best_model_name]["best_params"]
        base_model = get_models_and_param_grids()[best_model_name]["model"]
        final_model = base_model.set_params(**best_params)
    final_model.fit(X_full, y_full)
    y_pred = final_model.predict(X_test)
    print(f"  Test Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\n", classification_report(y_test, y_pred, target_names=class_names))
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=class_names, yticklabels=class_names)
    plt.title(f"Confusion Matrix ({best_model_name})")
    plt.ylabel("True"); plt.xlabel("Predicted")
    plt.show()
    return final_model
