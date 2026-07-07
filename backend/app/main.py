from __future__ import annotations

import logging
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import cache, tracking
from .database import AnalysisRun, Dataset, Rule, SessionLocal, Transaction, get_db, init_db
from .mining_engine import recommend_for_item, run_mining
from .sample_data import generate_transactions
from .schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    DatasetSummary,
    RecommendationOut,
    RuleOut,
    UploadRequest,
    UploadResponse,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mba.api")

app = FastAPI(
    title="Market Basket Analysis API",
    description="Association rule mining (Apriori / FP-Growth) for retail cross-sell insights.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to known frontend origin(s) in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    logger.info("Database initialized")


@app.get("/health", tags=["system"])
def health() -> dict:
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Datasets
# ---------------------------------------------------------------------------


@app.post("/api/v1/datasets/upload", response_model=UploadResponse, tags=["datasets"])
def upload_dataset(payload: UploadRequest, db: Session = Depends(get_db)) -> UploadResponse:
    if not payload.transactions:
        raise HTTPException(status_code=400, detail="At least one transaction is required")

    unique_items = set()
    for txn in payload.transactions:
        unique_items.update(i.strip().lower() for i in txn.items)

    dataset = Dataset(
        name=payload.dataset_name,
        n_transactions=len(payload.transactions),
        n_unique_items=len(unique_items),
    )
    db.add(dataset)
    db.flush()

    for txn in payload.transactions:
        db.add(
            Transaction(
                dataset_id=dataset.id,
                transaction_ref=txn.transaction_ref,
                items=",".join(sorted(i.strip().lower() for i in txn.items)),
            )
        )
    db.commit()
    db.refresh(dataset)

    return UploadResponse(
        dataset_id=dataset.id,
        dataset_name=dataset.name,
        n_transactions=dataset.n_transactions,
        n_unique_items=dataset.n_unique_items,
    )


@app.post("/api/v1/datasets/seed-demo", response_model=UploadResponse, tags=["datasets"])
def seed_demo_dataset(n: int = Query(500, ge=10, le=5000), db: Session = Depends(get_db)) -> UploadResponse:
    """Convenience endpoint: generates a realistic synthetic grocery dataset."""
    baskets = generate_transactions(n=n)
    payload = UploadRequest(
        dataset_name=f"Synthetic Grocery Demo ({n} baskets)",
        transactions=[{"items": b} for b in baskets],
    )
    return upload_dataset(payload, db)  # type: ignore[arg-type]


@app.get("/api/v1/datasets", response_model=List[DatasetSummary], tags=["datasets"])
def list_datasets(db: Session = Depends(get_db)) -> list[Dataset]:
    return db.query(Dataset).order_by(Dataset.created_at.desc()).all()


# ---------------------------------------------------------------------------
# Mining / analysis
# ---------------------------------------------------------------------------


@app.post("/api/v1/analyze", response_model=AnalyzeResponse, tags=["analysis"])
def analyze(req: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalyzeResponse:
    dataset = db.query(Dataset).filter(Dataset.id == req.dataset_id).first()
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")

    cache_key = cache.make_key(
        "analyze", req.dataset_id, req.algorithm, req.min_support, req.min_confidence, req.min_lift, req.max_len
    )
    cached = cache.get(cache_key)
    if cached is not None:
        logger.info("Cache hit for dataset %s", req.dataset_id)
        return AnalyzeResponse(**cached)

    txns = db.query(Transaction).filter(Transaction.dataset_id == req.dataset_id).all()
    if not txns:
        raise HTTPException(status_code=400, detail="Dataset has no transactions")

    baskets = [t.items.split(",") for t in txns]

    result = run_mining(
        baskets,
        algorithm=req.algorithm,
        min_support=req.min_support,
        min_confidence=req.min_confidence,
        min_lift=req.min_lift,
        max_len=req.max_len,
    )

    mlflow_run_id = tracking.log_run(
        algorithm=req.algorithm,
        params={
            "dataset_id": req.dataset_id,
            "min_support": req.min_support,
            "min_confidence": req.min_confidence,
            "min_lift": req.min_lift,
        },
        metrics={
            "n_frequent_itemsets": result.n_frequent_itemsets,
            "n_rules": result.n_rules,
            "duration_ms": result.duration_ms,
        },
    )

    run = AnalysisRun(
        dataset_id=req.dataset_id,
        algorithm=req.algorithm,
        min_support=req.min_support,
        min_confidence=req.min_confidence,
        min_lift=req.min_lift,
        n_frequent_itemsets=result.n_frequent_itemsets,
        n_rules=result.n_rules,
        duration_ms=result.duration_ms,
        mlflow_run_id=mlflow_run_id,
    )
    db.add(run)
    db.flush()

    for r in result.rules:
        db.add(
            Rule(
                run_id=run.id,
                antecedents=",".join(r["antecedents"]),
                consequents=",".join(r["consequents"]),
                support=r["support"],
                confidence=r["confidence"],
                lift=r["lift"],
                leverage=r["leverage"],
                conviction=r["conviction"],
            )
        )
    db.commit()

    top_rules = [
        RuleOut(
            antecedents=r["antecedents"],
            consequents=r["consequents"],
            support=r["support"],
            confidence=r["confidence"],
            lift=r["lift"],
            leverage=r["leverage"],
            conviction=r["conviction"],
        )
        for r in result.rules[:50]
    ]

    response = AnalyzeResponse(
        run_id=run.id,
        dataset_id=req.dataset_id,
        algorithm=req.algorithm,
        n_frequent_itemsets=result.n_frequent_itemsets,
        n_rules=result.n_rules,
        duration_ms=result.duration_ms,
        top_rules=top_rules,
    )
    cache.set(cache_key, response.model_dump())
    return response


@app.get("/api/v1/runs/{run_id}/rules", response_model=List[RuleOut], tags=["analysis"])
def get_rules(
    run_id: int,
    min_lift: float = Query(0.0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> list[RuleOut]:
    run = db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
    if run is None:
        raise HTTPException(status_code=404, detail="Analysis run not found")

    rules = (
        db.query(Rule)
        .filter(Rule.run_id == run_id, Rule.lift >= min_lift)
        .order_by(Rule.lift.desc(), Rule.confidence.desc())
        .limit(limit)
        .all()
    )
    return [
        RuleOut(
            antecedents=r.antecedents.split(","),
            consequents=r.consequents.split(","),
            support=r.support,
            confidence=r.confidence,
            lift=r.lift,
            leverage=r.leverage,
            conviction=r.conviction,
        )
        for r in rules
    ]


@app.get("/api/v1/runs/{run_id}/recommend", response_model=List[RecommendationOut], tags=["analysis"])
def recommend(run_id: int, item: str, top_k: int = Query(5, ge=1, le=20), db: Session = Depends(get_db)):
    run = db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
    if run is None:
        raise HTTPException(status_code=404, detail="Analysis run not found")

    rules = db.query(Rule).filter(Rule.run_id == run_id).all()
    rule_dicts = [
        {
            "antecedents": r.antecedents.split(","),
            "consequents": r.consequents.split(","),
            "confidence": r.confidence,
            "lift": r.lift,
        }
        for r in rules
    ]
    recs = recommend_for_item(rule_dicts, item, top_k=top_k)
    if not recs:
        raise HTTPException(status_code=404, detail=f"No recommendations found for '{item}'")
    return recs
