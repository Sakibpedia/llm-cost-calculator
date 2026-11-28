# llm-cost-calculator

Estimate spend from an `llm-gateway` JSONL log. Prices live in a JSON file you control — no live pricing API, no network.

```bash
llm-cost gateway.jsonl
llm-cost gateway.jsonl --prices prices.json --out cost.json
```

Price table format (USD per 1M tokens):

```json
{"gpt-4o-mini": {"prompt": 0.15, "completion": 0.60}}
```

Models missing from the table are reported in `unknown_models` and cost nothing — the tool never guesses a price.

`python -m unittest discover -s tests` — 4 tests. MIT licensed.
