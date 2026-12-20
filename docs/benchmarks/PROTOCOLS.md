# Ollama protocol trials

The harness requested two specific text files in a temporary workspace. Only writes to those paths were approved. Each case has a 150-second ceiling and a four-step budget. A pass requires both expected values after trimming whitespace and no runtime error. Each model used JSON → native → native → JSON order. The [first comparison](protocols.jsonl) exposed missing calls on Qwen. The [revised comparison](protocols-revised.jsonl) used an explicit native call prompt and allowed fallback to JSON. Native-first results include that recovery cost.

| Revised mode | Files passed | JSON fallbacks | Seconds for each trial | Reported tokens per trial |
| --- | ---: | ---: | --- | ---: |
| Qwen2.5 Coder 3B Q5, JSON | 2/2 | 0 | 15.69, 16.92 | 175 |
| Qwen2.5 Coder 3B Q5, native first | 2/2 | 2 | 46.62, 20.81 | 553 |
| Gemma 4 E2B QAT, JSON | 2/2 | 0 | 42.71, 71.87 | 374 |
| Gemma 4 E2B QAT, native first | 2/2 | 0 | 60.75, 63.88 | 429 |

Keep JSON as the default. Native tool selection worked directly on Gemma in these runs. Qwen used a second generation to obtain a JSON action both times. CPU contention, concurrent builds and model loading affect timing. Two trials per mode do not support reliable tail latency claims. The trials do not measure complex applications, tool safety or Python correctness. Further validation of native envelopes was added after the revised runner started.

To repeat with the current checkout and existing Ollama models, run from the checkout root.

```sh
PYTHONPATH="$PWD" .venv/bin/python benchmarks/protocols.py --pairs 2 qwen2.5-coder:3b-instruct-q5_K_M gemma4:e2b-it-qat
```

## Local read and write regression

Run `PYTHONPATH=. .venv/bin/python benchmarks/protocols.py MODEL --tasks python lookup --modes json --pairs 1` with an installed Ollama model. Python checks syntax tree equality without executing model output. Lookup checks exact trimmed file content. Use `python benchmarks/compare_trials.py docs/benchmarks/coder-final.jsonl` for per-task totals. Summaries include failures and omit p90 below ten samples.

In coder-smoke.jsonl all three Qwen sizes passed Python but skipped tools on lookup. Routing the read before the write helped two (coder-retest). Constraining paths alone (coder-pinned) still allowed extra actions. With tools closed after the requested write all three passed (coder-final). One sample each, different warm states, no inference about general speed or multi-file reliability.
