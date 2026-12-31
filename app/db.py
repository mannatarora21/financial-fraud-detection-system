import re
import os
from contextlib import contextmanager, closing
from psycopg2 import connect
from psycopg2.extras import RealDictCursor, Json


@contextmanager
def cursor():
    with (
        closing(connect(os.environ["DATABASE_URL"], connect_timeout=5)) as conn,
        conn,
        conn.cursor(cursor_factory=RealDictCursor) as query,
    ):
        yield query


def store(payload, score=None, flag=None, risk=None, reasons=None):
    with cursor() as q:
        q.execute(
            "INSERT INTO payments(payload,score,is_fraud,risk,reasons) VALUES (%s,%s,%s,%s,%s) RETURNING id",
            (Json(payload), score, flag, risk, Json(reasons or [])),
        )
        return q.fetchone()["id"]


def history():
    with cursor() as q:
        q.execute(
            "SELECT payload,id,event_time,score,is_fraud,risk,reasons FROM payments ORDER BY id DESC LIMIT 500"
        )
        records = []
        for r in q.fetchall():
            item = r.pop("payload")
            records.append(
                {
                    **item,
                    **r,
                    "amount": item["TransactionAmount"],
                    "location": item["Location"],
                    "fraud_probability": r["score"],
                    "transaction_id": r["id"],
                    "transaction_type": item["TransactionType"],
                    **{
                        re.sub(r"(?<!^)(?=[A-Z])", "_", k).lower(): v
                        for k, v in item.items()
                    },
                }
            )
        return records


def save_vector(request, score, flag):
    with cursor() as q:
        q.execute(
            "INSERT INTO vector_transactions VALUES (%s,%s,%s,%s,%s,%s)",
            (request.id, request.account, request.time, request.features, score, flag),
        )
        if flag:
            q.execute(
                "INSERT INTO alerts(transaction_id,alert_type) VALUES (%s,'HIGH_RISK')",
                (request.id,),
            )
