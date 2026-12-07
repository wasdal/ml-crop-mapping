"""Train and evaluate classifiers on embeddings, with spatial cross-validation."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODELS = {
    "knn": lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)),
    "logreg": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=1.0)),
    "rf": lambda: RandomForestClassifier(n_estimators=300, n_jobs=-1, class_weight="balanced_subsample"),
    "hgb": lambda: HistGradientBoostingClassifier(max_iter=300, learning_rate=0.1),
    "mlp": lambda: make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(256, 128),
                                                                  early_stopping=True, max_iter=300)),
}


def spatial_blocks(lon: np.ndarray, lat: np.ndarray, block_deg: float = 0.5) -> np.ndarray:
    """Block id for each sample. Samples in the same block are never split between train and test."""
    return (np.floor(lon / block_deg).astype(int) * 10000 + np.floor(lat / block_deg).astype(int))


def spatial_cv(X, y, groups, model_name="logreg", n_splits=5) -> dict:
    """Out-of-fold predictions with GroupKFold, so test blocks are unseen in training."""
    oof = np.zeros_like(y)
    for tr, te in GroupKFold(n_splits=n_splits).split(X, y, groups):
        m = MODELS[model_name]().fit(X[tr], y[tr])
        oof[te] = m.predict(X[te])
    labels = np.unique(y)
    return {
        "model": model_name,
        "overall_accuracy": accuracy_score(y, oof),
        "macro_f1": f1_score(y, oof, average="macro"),
        "confusion": pd.DataFrame(confusion_matrix(y, oof, labels=labels), index=labels, columns=labels),
        "report": classification_report(y, oof, zero_division=0),
        "oof": oof,
    }


def compare(X, y, groups, names=("knn", "logreg", "rf", "hgb", "mlp")) -> pd.DataFrame:
    rows = []
    for n in names:
        r = spatial_cv(X, y, groups, n)
        rows.append({"model": n, "OA": r["overall_accuracy"], "macroF1": r["macro_f1"]})
    return pd.DataFrame(rows).sort_values("macroF1", ascending=False)


def fit(X, y, model_name="logreg"):
    return MODELS[model_name]().fit(X, y)
