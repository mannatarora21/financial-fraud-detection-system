from Feature_Generation import ROOT, NUM, CAT, EXTRA
import numpy as np, pandas as pd, joblib


def matrix():
    source = pd.read_csv(ROOT / "bank_transactions_featured.csv")
    norm, code = joblib.load(ROOT / "vector_transform.pkl")
    return np.concatenate(
        [norm.transform(source[NUM + EXTRA]), code.transform(source[CAT])], axis=1
    ).astype("float32")


if __name__ == "__main__":
    from datetime import datetime, timezone
    import json, uuid

    print(
        json.dumps(
            dict(
                id=uuid.uuid4().hex,
                account="DEMO",
                features=matrix()[0].tolist(),
                time=datetime.now(timezone.utc).isoformat(),
            )
        )
    )
