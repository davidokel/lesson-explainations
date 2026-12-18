"""Read only turn.completed counters from local Codex JSONL. Never retain prompts."""

import argparse
import json
from decimal import Decimal
from pathlib import Path


def measure(paths, rates=None):
    fields = ("input_tokens", "cached_input_tokens", "output_tokens")
    totals = dict.fromkeys(fields, 0)
    turns = 0
    seen = set()
    for path in paths:
        if path.resolve() in seen:
            raise ValueError("Duplicate usage file")
        seen.add(path.resolve())
        count = 0
        for line in path.read_text().splitlines():
            event = json.loads(line)
            if event.get("type") != "turn.completed":
                continue
            u = event["usage"]
            if (
                any(type(u.get(k)) != int or u[k] < 0 for k in fields)
                or u["cached_input_tokens"] > u["input_tokens"]
            ):
                raise ValueError("Invalid or incomplete usage counters")
            for k in fields:
                totals[k] += u[k]
            count += 1
        if not count:
            raise ValueError("No completed turns. Leave unavailable usage null.")
        turns += count
    a, b, c = totals.values()
    totals.update(codex_tokens=a + c, turns=turns, cost=None)
    if rates is not None:
        rates = list(map(Decimal, rates))
        if len(rates) != 3 or any(not r.is_finite() or r < 0 for r in rates):
            raise ValueError("Supply three nonnegative rates")
        totals["estimated_cost"] = float(
            sum(n * r for n, r in zip((a - b, b, c), rates)) / 1000000
        )
        totals["rates_per_million"] = list(map(str, rates))
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("logs", type=Path, nargs="+")
    parser.add_argument("--rates", nargs=3, metavar=("INPUT", "CACHED", "OUTPUT"))
    args = parser.parse_args()
    from release import fingerprint

    path = args.movie.parent / (args.movie.stem + "-review") / "build.json"
    report = json.loads(path.read_text())
    if report["export_sha256"] != fingerprint(args.movie):
        parser.error("Export changed")
    counts = measure(args.logs, args.rates)
    for key in ("estimated_cost", "rates_per_million"):
        report.pop(key, None)
    report.update(counts)
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(counts))
