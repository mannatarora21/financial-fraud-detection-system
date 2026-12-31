from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, FiniteFloat, Field
from fastapi.staticfiles import StaticFiles
from Feature_Generation import ROOT
from . import db, scoring
from .api import router

app = FastAPI(title="Financial Fraud Detection System")
app.include_router(router, prefix="/api")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class Payment(BaseModel):
    account_id: str = Field(min_length=1)
    TransactionAmount: FiniteFloat
    CustomerAge: int
    TransactionDuration: FiniteFloat
    LoginAttempts: int
    AccountBalance: FiniteFloat
    user_transaction_count: FiniteFloat
    user_avg_transaction_amount: FiniteFloat
    deviation_from_user_avg: FiniteFloat
    transaction_hour: int = Field(ge=0, le=23)
    transaction_day_of_week: int = Field(ge=0, le=6)
    TransactionType: str
    Location: str
    Channel: str
    CustomerOccupation: str
    user_primary_location: str
    is_unusual_location: str | bool | int


@app.post("/transactions/ingest")
def receive(item: Payment):
    payload = item.model_dump()
    db.store(payload)
    return dict(message="Transaction ingested successfully", data=payload)


@app.post("/transactions/score")
def evaluate(item: Payment):
    payload = item.model_dump()
    result = scoring.score(payload)
    result["id"] = db.store(
        payload,
        result["anomaly_score"],
        result["is_fraud"],
        result["risk"],
        result["reasons"],
    )
    return result


@app.get("/transactions/history")
def recent():
    return db.history()


# After "npm run build" the website is served from this same address.
site = ROOT / "frontend/dist"
if site.is_dir():
    app.mount("/", StaticFiles(directory=site, html=True))
