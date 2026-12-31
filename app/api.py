from datetime import datetime
import asyncio, os, json
from fastapi import APIRouter, Depends, WebSocket, HTTPException
import redis, redis.asyncio as aio
import onnxruntime as rt
import numpy as np
from psycopg2.errors import UniqueViolation
from pydantic import BaseModel, Field, FiniteFloat
from Feature_Generation import ROOT
from .auth import operator
from .db import save_vector

router = APIRouter()
url = os.environ["REDIS_URL"]
cache = redis.Redis.from_url(url, socket_timeout=3)
options = rt.SessionOptions()
options.intra_op_num_threads = 2
runtime = rt.InferenceSession(
    os.getenv("MODEL_PATH", str(ROOT / "app/payments.onnx")),
    options,
    providers=["CPUExecutionProvider"],
)


class BatchItem(BaseModel):
    id: str = Field(min_length=1, max_length=200)
    account: str = Field(min_length=1, max_length=200)
    time: datetime
    features: list[FiniteFloat] = Field(min_length=204, max_length=204)


@router.post("/transactions/ingest")
def enqueue(item: BatchItem):
    payload = item.model_dump(mode="json")
    payload["features"] = json.dumps(payload["features"])
    cache.xadd("transactions", payload)
    return dict(status="queued")


@router.post("/transactions/score")
def classify(item: BatchItem, probability: bool = False, user=Depends(operator)):
    x = np.array([item.features], dtype=np.float32)
    label, dist = runtime.run(None, {runtime.get_inputs()[0].name: x})
    value = float(dist[0, 1] if probability else label[0])
    flag = value >= 0.3 if probability else value > 0.5
    try:
        save_vector(item, value, flag)
    except UniqueViolation:
        raise HTTPException(409, "Transaction ID already recorded")
    with cache.pipeline() as pipe:
        pipe.hset("user:" + item.account, "last_score", value)
        if flag:
            message = {"transaction_id": item.id, "score": value}
            pipe.xadd("alerts", message)
            pipe.publish("alerts", json.dumps(message))
        pipe.execute()
    return {("fraud_probability" if probability else "score"): value, "is_fraud": flag}


@router.websocket("/ws/alerts")
async def notifications(socket: WebSocket):
    async with (
        aio.Redis.from_url(url, decode_responses=True) as client,
        client.pubsub() as sub,
    ):
        await sub.subscribe("alerts")
        await sub.get_message(timeout=4)
        await socket.accept()

        async def listen():
            async for packet in sub.listen():
                if packet["type"] == "message":
                    await socket.send_text(packet["data"])

        sender = asyncio.create_task(listen())
        try:
            while (await socket.receive())["type"] != "websocket.disconnect":
                pass
        finally:
            sender.cancel()
            await asyncio.gather(sender, return_exceptions=True)
