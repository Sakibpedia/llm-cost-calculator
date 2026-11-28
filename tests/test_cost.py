import json
import tempfile
import unittest
from pathlib import Path

from llm_cost import DEFAULT_PRICES, estimate, load_prices
from llm_cost.cli import main


class CostTests(unittest.TestCase):
    def test_estimate_uses_price_table(self):
        entries = [
            {"model": "gpt-4o-mini", "prompt_tokens": 1000, "completion_tokens": 500},
            {"model": "gpt-4o-mini", "prompt_tokens": 1000, "completion_tokens": 0},
        ]
        result = estimate(entries, DEFAULT_PRICES)
        self.assertEqual(result["models"]["gpt-4o-mini"]["prompt_usd"], 0.3)
        self.assertEqual(result["models"]["gpt-4o-mini"]["completion_usd"], 0.3)
        self.assertEqual(result["total_usd"], 0.6)
        self.assertEqual(result["unknown_models"], [])

    def test_unknown_model_is_reported_not_guessed(self):
        result = estimate([{"model": "mystery", "prompt_tokens": 10}], DEFAULT_PRICES)
        self.assertEqual(result["unknown_models"], ["mystery"])
        self.assertEqual(result["total_usd"], 0)

    def test_load_custom_prices(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "prices.json"
            path.write_text(json.dumps({"m": {"prompt": 1, "completion": 2}}), encoding="utf-8")
            self.assertEqual(load_prices(path)["m"]["completion"], 2)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "log.jsonl"
            log.write_text(json.dumps({"model": "gpt-4o-mini", "prompt_tokens": 1000}) + "\n", encoding="utf-8")
            self.assertEqual(main([str(log)]), 0)


if __name__ == "__main__":
    unittest.main()
