from uuid import uuid4
from datetime import datetime, timezone
import numpy as np, joblib
from fastapi.testclient import TestClient
from run import app
from app.auth import issue
from app.api import runtime, cache
from app.db import cursor
from model.vector import matrix
from Feature_Generation import ROOT

http = TestClient(app)


def test_payment():
    payload = dict(
        account_id=uuid4().hex,
        TransactionAmount=340.2,
        TransactionDuration=38,
        CustomerAge=38,
        LoginAttempts=1,
        AccountBalance=4000,
        user_transaction_count=5,
        user_avg_transaction_amount=300,
        deviation_from_user_avg=40.2,
        transaction_hour=9,
        transaction_day_of_week=1,
        TransactionType="Credit",
        Location="Dehradun",
        Channel="Web",
        CustomerOccupation="Engineer",
        user_primary_location="Dehradun",
        is_unusual_location="False",
    )
    assert http.post("/transactions/ingest", json=payload).json()["data"] == payload
    score = http.post("/transactions/score", json=payload).json()
    assert score["is_fraud"] == (score["anomaly_score"] > 0)
    history = [
        r
        for r in http.get("/transactions/history").json()
        if r["account_id"] == payload["account_id"]
    ]
    assert history[0]["login_attempts"] == 1 and history[0]["customer_age"] == 38
    assert len(history) == 2 and history[1]["is_fraud"] is None
    assert history[0]["fraud_probability"] == score["anomaly_score"]
    assert http.post("/transactions/score", json={}).status_code == 422


def test_vector():
    x = matrix()
    prob = joblib.load(ROOT / "xgb_model.pkl").predict_proba(x)[:, 1]
    output = runtime.run(None, {"payments": x})[1][:, 1]
    assert np.allclose(output, prob, atol=1e-5), np.max(abs(output - prob))
    key = uuid4().hex
    body = dict(
        account=key,
        id=key,
        features=x[prob.argmax()].tolist(),
        time=datetime.now(timezone.utc).isoformat(),
    )
    assert http.post("/api/transactions/ingest", json=body).json() == {
        "status": "queued"
    }
    assert cache.xrevrange("transactions", count=1)[0][1][b"id"] == key.encode()
    endpoint = "/api/transactions/score"
    assert http.post(endpoint, json=body).status_code == 401
    auth = {"Authorization": "Bearer " + issue("integration")}
    with http.websocket_connect("/api/ws/alerts") as ws:
        result = http.post(endpoint, headers=auth, json=body)
        assert result.json() == {"is_fraud": True, "score": 1}
        assert ws.receive_json()["transaction_id"] == key
    with cursor() as q:
        q.execute("SELECT * FROM alerts WHERE transaction_id=%s", (key,))
        assert q.fetchone()["alert_type"] == "HIGH_RISK"
    assert float(cache.hget("user:" + key, "last_score")) == 1
    assert http.post(endpoint, headers=auth, json=body).status_code == 409
    body.update(id=uuid4().hex, features=x[prob.argmin()].tolist())
    result = http.post(endpoint + "?probability=true", headers=auth, json=body).json()
    assert (
        result["is_fraud"] == False
        and abs(result["fraud_probability"] - prob.min()) < 1e-5
    )
    body["features"] = []
    assert http.post(endpoint, headers=auth, json=body).status_code == 422


def test_score_reacts_to_behaviour():
    from app.scoring import score

    normal = dict(
        TransactionAmount=450, user_avg_transaction_amount=500, AccountBalance=18000,
        LoginAttempts=1, TransactionDuration=42, transaction_hour=14,
        Location="Dehradun", user_primary_location="Dehradun",
    )
    calm = score(normal)
    assert not calm["is_fraud"] and calm["reasons"] == []
    big = score({**normal, "TransactionAmount": 6000})
    assert big["is_fraud"] and big["anomaly_score"] > calm["anomaly_score"]
    assert "12 times" in big["reasons"][0]
    less = score({**normal, "TransactionAmount": 100})
    assert not less["is_fraud"] and less["risk"] <= calm["risk"]
    for times in (8, 10, 20):
        assert score({**normal, "TransactionAmount": 500 * times})["is_fraud"], times
    night = score({**normal, "TransactionAmount": 1500, "LoginAttempts": 6, "transaction_hour": 3, "Location": "Kochi"})
    assert night["is_fraud"] and len(night["reasons"]) == 4
