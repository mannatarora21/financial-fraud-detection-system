"""Save the form model as JSON, so the online demo can run it in the browser."""

import json
import joblib, numpy as np, pandas as pd
from sklearn.ensemble._iforest import _average_path_length
from Feature_Generation import ROOT, SIGNALS, signals


def tree(t):
    """Each node is [signal, threshold, left, right]. A leaf is its path length."""
    out, extra = [], _average_path_length(t.n_node_samples)

    def walk(node, depth):
        i = len(out)
        out.append(None)
        if t.children_left[node] < 0:
            out[i] = round(float(depth + extra[node]), 6)
        else:
            left = walk(t.children_left[node], depth + 1)
            right = walk(t.children_right[node], depth + 1)
            out[i] = [int(t.feature[node]), float(t.threshold[node]), left, right]
        return i

    walk(0, 0)
    return out


def export():
    saved = joblib.load(ROOT / "iso_forest_model.pkl")
    forest = saved["forest"]
    data = dict(
        signals=SIGNALS,
        typical=saved["typical"],
        scores=[round(float(s), 6) for s in saved["scores"]],
        offset=float(forest.offset_),
        scale=len(forest.estimators_)
        * float(_average_path_length(np.array([forest.max_samples_]))[0]),
        trees=[tree(e.tree_) for e in forest.estimators_],
    )
    folder = ROOT / "frontend/src/demo"
    (folder / "model.json").write_text(json.dumps(data, separators=(",", ":")))
    from app.scoring import score

    rows = pd.read_csv(ROOT / "bank_transactions_featured.csv").sample(60, random_state=1)
    keep = [
        "TransactionAmount", "user_avg_transaction_amount", "AccountBalance",
        "LoginAttempts", "TransactionDuration", "transaction_hour",
        "Location", "user_primary_location",
    ]
    checks = [dict(payment=p, result=score(p)) for p in json.loads(rows[keep].to_json(orient="records"))]
    (folder / "checks.json").write_text(json.dumps(checks))


if __name__ == "__main__":
    export()
