# Local skills comparison

Baseline commit `f15111d` and the Skills release ran sequentially on the same machine using Ollama. Each pair uses the same model tag, task and six-call, six-iteration, 150-second limits. Each case uses a fresh temporary workspace. The table compares the repeat baseline with the skills run. The agent cannot run generated commands. The evaluator runs Python checks separately under Bubblewrap.

A pass requires the expected files, successful checks and a return without an exception or timeout. A write receipt can remain unverified inside Rivet. For the two-file task the evaluator compares text after trimming outer whitespace. Python checks compile and exercise clamp on seven inputs. The project task also requires a successful plan call and a README example. These are small probes, not full application tests.

| Metric | Baseline | Skills |
| --- | ---: | ---: |
| Passed | 8 | 9 |
| Checks passed even if timed out | 9 | 9 |
| Timeouts | 4 | 2 |
| Tool calls | 17 | 17 |
| Reported tokens | 6936 | 6859 |
| Total seconds | 815.6 | 598.6 |
| Median seconds | 14.5 | 14.5 |

| Model | Task | Baseline | Skills | Seconds before → after | Tokens before → after |
| --- | --- | --- | --- | ---: | ---: |
| qwen2.5-coder:0.5b-instruct-q8_0 | batch | pass | pass | 6.93 → 6.1 | 185 → 175 |
| qwen2.5-coder:0.5b-instruct-q8_0 | python | pass | pass | 3.26 → 3.72 | 171 → 189 |
| qwen2.5-coder:0.5b-instruct-q8_0 | plan | timeout / missing file | missing example | 150.05 → 17.86 | 2535 → 1096 |
| qwen2.5-coder:1.5b-instruct-q4_K_M | batch | pass | pass | 12.16 → 27.6 | 185 → 175 |
| qwen2.5-coder:1.5b-instruct-q4_K_M | python | pass | pass | 6.89 → 11.17 | 171 → 167 |
| qwen2.5-coder:1.5b-instruct-q4_K_M | plan | timeout / pass | error / missing file | 150.05 → 59.11 | 1673 → 800 |
| qwen3:0.6b | batch | pass | pass | 16.2 → 9.07 | 193 → 168 |
| qwen3:0.6b | python | behavior | behavior | 10.36 → 4.53 | 207 → 184 |
| LiquidAI/lfm2.5-350m:latest | batch | contents | contents | 9.11 → 4.38 | 195 → 170 |
| LiquidAI/lfm2.5-350m:latest | python | behavior | pass | 6.28 → 3.72 | 185 → 187 |
| sam860/LFM2:700m | batch | contents | contents | 16.66 → 9.24 | 185 → 176 |
| sam860/LFM2:700m | python | pass | pass | 12.73 → 19.35 | 200 → 560 |
| lfm3:1.7b | batch | timeout / missing file | timeout / missing file | 150.11 → 150.04 | 0 → 899 |
| lfm3:1.7b | python | timeout / missing file | timeout / missing file | 150.12 → 150.07 | 0 → 905 |
| gemma4:e2b-it-qat | batch | pass | pass | 61.58 → 49.21 | 354 → 374 |
| gemma4:e2b-it-qat | python | pass | pass | 53.12 → 73.48 | 497 → 634 |

Elapsed time includes model loading and waits, excluding external grading. Compilation, UI tests and packaging overlapped parts of the [initial baseline](baseline.jsonl). The skills run and a repeat baseline ran afterward without those jobs. Runs were not randomized and the new engine was measured only once, so elapsed times are descriptive only. Cancelled requests may lack token reports. The skills column in the raw data records observed event labels, not every step attempted before cancellation.

See [baseline repeat](baseline-repeat.jsonl), [skills](skills.jsonl), [runner](../../benchmarks/skills.py) and [comparison](../../benchmarks/report.py). Run the runner with PYTHONPATH set to the engine checkout and the label as its argument, saving stdout to the corresponding JSONL file. Use a separate checkout for the baseline. Run the comparison from the repository root.
