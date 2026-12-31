"""Train both models and measure them on payments they have not seen."""

import sys
import joblib, numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    RocCurveDisplay,
    average_precision_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier
from Feature_Generation import CAT, CITIES, EXTRA, JOBS, NUM, ROOT, signals


def report(name, truth, score, flagged):
    return (
        f"{name}\n"
        f"  frauds caught      {recall_score(truth, flagged):.0%}\n"
        f"  flags that were right {precision_score(truth, flagged):.0%}\n"
        f"  ROC AUC            {roc_auc_score(truth, score):.3f}\n"
        f"  average precision  {average_precision_score(truth, score):.3f}\n"
    )


def split():
    df = pd.read_csv(ROOT / "bank_transactions_featured.csv")
    return train_test_split(
        df, test_size=0.30, stratify=df.planted_fraud, random_state=34
    )


def fit_form():
    """Isolation Forest. It never sees which payments are the planted frauds."""
    train, test = split()
    x, unseen = signals(train), signals(test)
    forest = IsolationForest(
        n_estimators=300, max_samples=512, contamination=0.05, random_state=34, n_jobs=1
    ).fit(x)
    seen = np.sort(-forest.decision_function(x))
    joblib.dump(
        dict(forest=forest, typical=x.median().to_dict(), scores=seen),
        ROOT / "iso_forest_model.pkl",
        compress=3,
    )
    score = -forest.decision_function(unseen)
    return report(
        "Form model (Isolation Forest, 6 signals)", test.planted_fraud, score, score > 0
    ), (test.planted_fraud, score)


def fit_vector():
    """XGBoost on 204 columns. It learns from the planted frauds."""
    train, test = split()
    names = NUM + EXTRA
    scaler = StandardScaler().fit(train[names])
    encoder = OneHotEncoder(
        categories=[["Credit", "Debit"], CITIES, ["ATM", "Online", "Branch"], JOBS, CITIES],
        sparse_output=False,
        handle_unknown="ignore",
    ).fit(train[CAT].astype(str))

    def matrix(df):
        return np.column_stack(
            (scaler.transform(df[names]), encoder.transform(df[CAT].astype(str)))
        ).astype("float32")

    x = matrix(train)
    assert x.shape[1] == 204
    y = train.planted_fraud
    model = XGBClassifier(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.1,
        random_state=34,
        n_jobs=2,
        scale_pos_weight=(y == 0).sum() / y.sum(),
    ).fit(x, y)
    joblib.dump((scaler, encoder), ROOT / "vector_transform.pkl", compress=3)
    joblib.dump(model, ROOT / "xgb_model.pkl", compress=3)
    score = model.predict_proba(matrix(test))[:, 1]
    return report(
        "Vector model (XGBoost, 204 columns)", test.planted_fraud, score, score > 0.5
    ), (test.planted_fraud, score)


def fit(compact=False):
    if compact:
        print(fit_form()[0])
        return
    form, form_curve = fit_form()
    vector, vector_curve = fit_vector()
    train, test = split()
    text = (
        f"Measured on {len(test)} made-up payments kept out of training, "
        f"{int(test.planted_fraud.sum())} of them planted frauds.\n\n{form}\n{vector}"
    )
    (ROOT / "model/metrics.txt").write_text(text)
    print(text)
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    ax = RocCurveDisplay.from_predictions(*form_curve, name="Isolation Forest").ax_
    RocCurveDisplay.from_predictions(*vector_curve, name="XGBoost", ax=ax)
    ax.set_title("Made-up payments kept out of training")
    plt.savefig(ROOT / "model/roc.png", dpi=130, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    fit(compact="--form" in sys.argv)
