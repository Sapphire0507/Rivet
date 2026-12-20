"""Summarize protocol trials without dropping failures or mixing workloads."""

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["model"], row.get("task", "pair"), row["protocol"]].append(row)
    for key, trials in sorted(groups.items()):
        elapsed = sorted(r["seconds"] for r in trials)
        n = len(trials)
        yield {
            "model": key[0],
            "task": key[1],
            "protocol": key[2],
            "runs": n,
            "passes": sum(r["passed"] for r in trials),
            "fallbacks": sum(r["fallback"] for r in trials),
            "recoveries": sum(r["recovery_steps"] for r in trials),
            "median_seconds": round(median(elapsed), 2),
            "p90_seconds": elapsed[math.ceil(0.9 * n) - 1] if n >= 10 else None,
            "total_tokens": sum(r["tokens"] for r in trials),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    rows = (
        json.loads(line)
        for path in args.files
        for line in path.read_text().splitlines()
        if line.strip()
    )
    for group in summarize(rows):
        print(json.dumps(group))


if __name__ == "__main__":
    main()
