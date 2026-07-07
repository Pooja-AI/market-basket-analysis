"""Generates a realistic synthetic grocery transaction set for demos and tests."""
from __future__ import annotations

import random

_DEPARTMENTS = {
    "bakery": ["bread", "bagels", "croissant", "muffins"],
    "dairy": ["milk", "butter", "cheese", "yogurt", "eggs"],
    "produce": ["bananas", "apples", "onions", "tomatoes", "lettuce", "avocado"],
    "pantry": ["pasta", "rice", "olive oil", "peanut butter", "cereal"],
    "beverages": ["coffee", "orange juice", "soda", "tea"],
    "snacks": ["chips", "cookies", "chocolate", "crackers"],
    "household": ["paper towels", "dish soap", "trash bags"],
}

# Hand-tuned affinities so the demo dataset yields interesting rules
_AFFINITIES = [
    (["bread", "butter"], 0.6),
    (["bread", "eggs", "milk"], 0.45),
    (["pasta", "olive oil"], 0.5),
    (["coffee", "milk"], 0.4),
    (["chips", "soda"], 0.55),
    (["cereal", "milk"], 0.5),
    (["cookies", "milk"], 0.35),
    (["tomatoes", "onions", "olive oil"], 0.3),
    (["peanut butter", "bread"], 0.4),
]

_ALL_ITEMS = [item for items in _DEPARTMENTS.values() for item in items]


def generate_transactions(n: int = 500, seed: int = 42) -> list[list[str]]:
    rng = random.Random(seed)
    transactions = []
    for _ in range(n):
        basket = set()

        # Seed the basket with 0-2 affinity groups
        for group, prob in _AFFINITIES:
            if rng.random() < prob:
                basket.update(group)

        # Add a few random extra items for noise/realism
        extra_count = rng.randint(0, 3)
        basket.update(rng.sample(_ALL_ITEMS, k=extra_count))

        if not basket:
            basket.add(rng.choice(_ALL_ITEMS))

        transactions.append(sorted(basket))
    return transactions
