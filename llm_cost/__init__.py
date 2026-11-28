"""Cost estimation from usage logs using a price table you own."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

__version__ = "0.1.0"

DEFAULT_PRICES = {
    "gpt-4o-mini": {"prompt": 0.15, "completion": 0.60},
    "gpt-4o": {"prompt": 2.50, "completion": 10.00},
    "claude-3-5-sonnet": {"prompt": 3.00, "completion": 15.00},
}


def load_prices(path: str | Path | None = None) -> dict:
    if path is None:
        return dict(DEFAULT_PRICES)
    return json.loads(Path(path).read_text(encoding="utf-8"))


def estimate(entries: list[dict], prices: dict) -> dict:
    """Return totals and per-model cost in USD. Unknown models are listed, not guessed."""
    rows: dict[str, dict] = defaultdict(lambda: {"prompt_tokens": 0, "completion_tokens": 0, "requests": 0})
    unknown: set[str] = set()
    for entry in entries:
        model = entry.get("model", "unknown")
        row = rows[model]
        row["requests"] += 1
        row["prompt_tokens"] += int(entry.get("prompt_tokens", 0))
        row["completion_tokens"] += int(entry.get("completion_tokens", 0))
        if model not in prices:
            unknown.add(model)
    models = {}
    for model, row in rows.items():
        price = prices.get(model, {"prompt": 0.0, "completion": 0.0})
        prompt_cost = row["prompt_tokens"] / 1000 * price["prompt"]
        completion_cost = row["completion_tokens"] / 1000 * price["completion"]
        models[model] = {
            "requests": row["requests"],
            "prompt_tokens": row["prompt_tokens"],
            "completion_tokens": row["completion_tokens"],
            "prompt_usd": round(prompt_cost, 6),
            "completion_usd": round(completion_cost, 6),
            "total_usd": round(prompt_cost + completion_cost, 6),
        }
    return {
        "models": dict(sorted(models.items())),
        "total_usd": round(sum(m["total_usd"] for m in models.values()), 6),
        "unknown_models": sorted(unknown),
    }
