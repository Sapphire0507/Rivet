"""Compare paired runs of benchmarks/skills.py from the repository root."""

import json
from pathlib import Path
from statistics import median

folder = Path("docs/benchmarks")
runs = [
    [json.loads(line) for line in (folder / f"{name}.jsonl").read_text().splitlines()]
    for name in ("baseline-repeat", "skills")
]
baseline, skills = runs
keys = [(row["model"], row["task"]) for row in baseline]
assert len(set(keys)) == len(keys) == 16 and keys == [
    (row["model"], row["task"]) for row in skills
]

print("""# Local skills comparison

Baseline commit `f15111d` and the Skills release ran sequentially on the same machine using Ollama. Each pair uses the same model tag, task and six-call, six-iteration, 150-second limits. Each case uses a fresh temporary workspace. The table compares the repeat baseline with the skills run. The agent cannot run generated commands. The evaluator runs Python checks separately under Bubblewrap.

A pass requires the expected files, successful checks and a return without an exception or timeout. A write receipt can remain unverified inside Rivet. For the two-file task the evaluator compares text after trimming outer whitespace. Python checks compile and exercise clamp on seven inputs. The project task also requires a successful plan call and a README example. These are small probes, not full application tests.

| Metric | Baseline | Skills |
| --- | ---: | ---: |""")
for label, measure in [
    ("Passed", lambda rows: sum(r["success"] for r in rows)),
    (
        "Checks passed even if timed out",
        lambda rows: sum(r["result"] == "pass" for r in rows),
    ),
    ("Timeouts", lambda rows: sum(r["error"].startswith("TimeoutError") for r in rows)),
    ("Tool calls", lambda rows: sum(r["calls"] for r in rows)),
    ("Reported tokens", lambda rows: sum(r["tokens"] for r in rows)),
    ("Total seconds", lambda rows: round(sum(r["seconds"] for r in rows), 1)),
    ("Median seconds", lambda rows: round(median(r["seconds"] for r in rows), 1)),
]:
    print(f"| {label} | {measure(baseline)} | {measure(skills)} |")


def outcome(r):
    return (
        "timeout / "
        if r["error"].startswith("TimeoutError")
        else "error / "
        if r["error"]
        else ""
    ) + r["result"]


print("""
| Model | Task | Baseline | Skills | Seconds before → after | Tokens before → after |
| --- | --- | --- | --- | ---: | ---: |""")
for a, b in zip(baseline, skills, strict=True):
    print(
        f"| {a['model']} | {a['task']} | {outcome(a)} | {outcome(b)} | {a['seconds']} → {b['seconds']} | {a['tokens']} → {b['tokens']} |"
    )

print("""
Elapsed time includes model loading and waits, excluding external grading. Compilation, UI tests and packaging overlapped parts of the [initial baseline](baseline.jsonl). The skills run and a repeat baseline ran afterward without those jobs. Runs were not randomized and the new engine was measured only once, so elapsed times are descriptive only. Cancelled requests may lack token reports. The skills column in the raw data records observed event labels, not every step attempted before cancellation.

See [baseline repeat](baseline-repeat.jsonl), [skills](skills.jsonl), [runner](../../benchmarks/skills.py) and [comparison](../../benchmarks/report.py). Run the runner with PYTHONPATH set to the engine checkout and the label as its argument, saving stdout to the corresponding JSONL file. Use a separate checkout for the baseline. Run the comparison from the repository root.""")
