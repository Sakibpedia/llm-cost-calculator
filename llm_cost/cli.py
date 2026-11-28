"""CLI for cost estimation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import estimate, load_prices


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="llm-cost-calculator")
    parser.add_argument("log", help="gateway usage JSONL log")
    parser.add_argument("--prices", default=None, help="JSON price table; defaults to a small built-in table")
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    entries = [json.loads(line) for line in Path(args.log).read_text(encoding="utf-8").splitlines() if line.strip()]
    result = estimate(entries, load_prices(args.prices))
    text = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
