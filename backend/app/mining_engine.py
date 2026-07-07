"""
Association rule mining engine.

Wraps mlxtend's Apriori / FP-Growth implementations behind a single
`run_mining` entrypoint that:
  1. One-hot encodes raw transactions (list[list[str]])
  2. Mines frequent itemsets
  3. Derives association rules with support / confidence / lift / leverage / conviction
  4. Returns clean, JSON-serialisable Python structures

Kept framework-agnostic (no FastAPI/DB imports) so it's independently testable.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import List

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder


@dataclass
class MiningResult:
    algorithm: str
    min_support: float
    min_confidence: float
    min_lift: float
    n_frequent_itemsets: int
    n_rules: int
    duration_ms: float
    rules: List[dict] = field(default_factory=list)


def _encode(transactions: List[List[str]]) -> pd.DataFrame:
    """One-hot encode a list of baskets into a boolean DataFrame (mlxtend format)."""
    cleaned = [[str(i).strip().lower() for i in basket if str(i).strip()] for basket in transactions]
    te = TransactionEncoder()
    te_array = te.fit(cleaned).transform(cleaned)
    return pd.DataFrame(te_array, columns=te.columns_)


def run_mining(
    transactions: List[List[str]],
    algorithm: str = "apriori",
    min_support: float = 0.02,
    min_confidence: float = 0.3,
    min_lift: float = 1.0,
    max_len: int | None = None,
) -> MiningResult:
    start = time.perf_counter()

    if not transactions:
        raise ValueError("No transactions supplied")

    encoded = _encode(transactions)

    if encoded.empty or encoded.shape[1] == 0:
        return MiningResult(
            algorithm=algorithm,
            min_support=min_support,
            min_confidence=min_confidence,
            min_lift=min_lift,
            n_frequent_itemsets=0,
            n_rules=0,
            duration_ms=(time.perf_counter() - start) * 1000,
            rules=[],
        )

    miner = apriori if algorithm == "apriori" else fpgrowth
    frequent_itemsets = miner(
        encoded, min_support=min_support, use_colnames=True, max_len=max_len
    )

    if frequent_itemsets.empty:
        return MiningResult(
            algorithm=algorithm,
            min_support=min_support,
            min_confidence=min_confidence,
            min_lift=min_lift,
            n_frequent_itemsets=0,
            n_rules=0,
            duration_ms=(time.perf_counter() - start) * 1000,
            rules=[],
        )

    rules_df = association_rules(
        frequent_itemsets, metric="confidence", min_threshold=min_confidence
    )
    rules_df = rules_df[rules_df["lift"] >= min_lift].copy()
    rules_df.sort_values(by=["lift", "confidence"], ascending=False, inplace=True)

    rules: List[dict] = []
    for _, row in rules_df.iterrows():
        rules.append(
            {
                "antecedents": sorted(list(row["antecedents"])),
                "consequents": sorted(list(row["consequents"])),
                "support": float(row["support"]),
                "confidence": float(row["confidence"]),
                "lift": float(row["lift"]),
                "leverage": float(row["leverage"]),
                "conviction": float(row["conviction"]) if row["conviction"] not in (float("inf"),) else 999.0,
            }
        )

    return MiningResult(
        algorithm=algorithm,
        min_support=min_support,
        min_confidence=min_confidence,
        min_lift=min_lift,
        n_frequent_itemsets=int(len(frequent_itemsets)),
        n_rules=int(len(rules)),
        duration_ms=(time.perf_counter() - start) * 1000,
        rules=rules,
    )


def recommend_for_item(rules: List[dict], item: str, top_k: int = 5) -> List[dict]:
    """Given already-mined rules, return the best consequents for a single item."""
    item = item.strip().lower()
    matches = [r for r in rules if item in r["antecedents"] and len(r["antecedents"]) == 1]
    matches.sort(key=lambda r: (r["lift"], r["confidence"]), reverse=True)
    out = []
    for r in matches[:top_k]:
        out.append(
            {
                "item": item,
                "recommended_with": r["consequents"],
                "confidence": r["confidence"],
                "lift": r["lift"],
            }
        )
    return out
