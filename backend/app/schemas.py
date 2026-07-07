from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class TransactionIn(BaseModel):
    transaction_ref: Optional[str] = None
    items: List[str] = Field(..., min_length=1)


class UploadRequest(BaseModel):
    dataset_name: str
    transactions: List[TransactionIn]


class UploadResponse(BaseModel):
    dataset_id: int
    dataset_name: str
    n_transactions: int
    n_unique_items: int


class AnalyzeRequest(BaseModel):
    dataset_id: int
    algorithm: str = Field("apriori", pattern="^(apriori|fpgrowth)$")
    min_support: float = Field(0.02, gt=0, le=1)
    min_confidence: float = Field(0.3, gt=0, le=1)
    min_lift: float = Field(1.0, ge=0)
    max_len: Optional[int] = Field(None, ge=1)


class RuleOut(BaseModel):
    antecedents: List[str]
    consequents: List[str]
    support: float
    confidence: float
    lift: float
    leverage: float
    conviction: float

    class Config:
        from_attributes = True


class AnalyzeResponse(BaseModel):
    run_id: int
    dataset_id: int
    algorithm: str
    n_frequent_itemsets: int
    n_rules: int
    duration_ms: float
    top_rules: List[RuleOut]


class RecommendationOut(BaseModel):
    item: str
    recommended_with: List[str]
    confidence: float
    lift: float


class DatasetSummary(BaseModel):
    id: int
    name: str
    n_transactions: int
    n_unique_items: int

    class Config:
        from_attributes = True
