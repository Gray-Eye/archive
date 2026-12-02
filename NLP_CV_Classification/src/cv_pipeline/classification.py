import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from xgboost import XGBClassifier

from .visualization import plot_cm, plot_tuning_results
from .data import RANDOM_STATE


def get_models_and_param_grids() -> dict:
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
) -> dict:
    print(f"\n--- Classification Tuning: {feature_name} ---")
    results = {}
    for model_name, config in get_models_and_param_grids().items():
        if model_name == "MultinomialNB" and np.any(X_train < 0):
            continue
        rs = RandomizedSearchCV(config["model"], config["params"], n_iter=30, cv=3,
                                scoring="accuracy", random_state=RANDOM_STATE, n_jobs=-1, verbose=0)
        rs.fit(X_train, y_train)
        val_score = rs.best_estimator_.score(X_val, y_val)
        results[model_name] = {
            "search_results": rs, "best_cv_score": rs.best_score_,
            "validation_accuracy": val_score, "best_params": rs.best_params_,
        }
    return results


def run_svc_grid_search(
    X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray, y_val: np.ndarray,
    svc_param_grid: dict,
) -> GridSearchCV:
    svc = SVC(probability=True, random_state=RANDOM_STATE)
    gs = GridSearchCV(svc, svc_param_grid, scoring="accuracy", cv=3, n_jobs=-1, verbose=0)
    gs.fit(X_train, y_train)
    print(f"  SVC Grid - Val: {gs.best_estimator_.score(X_val, y_val):.4f}")
    return gs


def run_final_evaluation(
    best_model_name: str, tuning_results: dict,
    X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray, y_val: np.ndarray,
    X_test: np.ndarray, y_test: np.ndarray, class_names: list[str],
) -> BaseEstimator:
    X_full = np.vstack([X_train, X_val])
    y_full = np.concatenate([y_train, y_val])
    if "SVC_fine_tuned" in tuning_results:
        final_model = tuning_results["SVC_fine_tuned"].best_estimator_
    else:
        params = tuning_results[best_model_name]["best_params"]
        final_model = get_models_and_param_grids()[best_model_name]["model"].set_params(**params)
    final_model.fit(X_full, y_full)
    y_pred = final_model.predict(X_test)
    print(f"  Test Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    plot_cm(confusion_matrix(y_test, y_pred), class_names, f"Final CM ({best_model_name})")
    return final_model
