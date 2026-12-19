# Rivet development status · 18 December 2026

See the [19 December runtime update](docs/improvements/RUNTIME_UPDATE.md) for the latest scheduling, command isolation, local MCP, memory and verification behavior. Earlier release notes below describe the initial preview.

See the [harness implementation report](docs/improvements/IMPLEMENTATION_REPORT.md) for the current preview, measured results and remaining work.

## Historical baseline

Phase 8, development preview 0.1.0.dev0. No Git repository was present. No commit or reset performed.

| Phase | Evidence |
| --- | --- |
| 0 | Host inspection, architecture and decisions in docs/architecture.md |
| 1 | Compatible gateway, profiles, SSE, mocked Groq and live Ollama text |
| 2 | Workspace, approvals, process limits and cancellation. 20 cumulative tests |
| 3 | Serial loop and model-driven plan tool. 22 tests |
| 4 | SQLite, approximate token budget and incremental term cache. 23 tests |
| 5 | Git inspection and failed verification feedback. 24 tests |
| 6 | Sequential role delegation and shared budgets. 25 tests |
| 7 | Twelve Python micro-project cases and scripted evaluation. 26 tests |
| 8 | CLI HTTP integration, configuration and stream hardening. 33 tests passed. Ruff format, Ruff lint and mypy passed. Wheel built and installed offline in a clean temporary environment. Configuration validation and model listing worked there. |

Tests ran on Linux with Python 3.15.2 outside the socket-restricted sandbox. The HTTP fixture exercised an installed-style CLI subprocess, write/read, rejected command, tool IDs and session replay. Scripted verification covered a failed command and successful retry. These are deterministic tests.

Ollama advertised qwen3:0.6b, sam860/LFM2:700m, LiquidAI/lfm2.5-350m:latest and lfm3:1.7b. Streaming worked on qwen3:0.6b. Its single locate trial failed the exact answer criterion after 2 iterations, 1 successful tool call, 2415 reported tokens and 115 seconds. No comparative ranking. Requested larger local models were absent. No live Groq request was made. Use a rotated key via environment only.

## Remaining release gates

1. Verify all three Groq aliases with doctor, a small prompt and the locate fixture. Install the selected local models separately and repeat under controlled resource limits. Review live call quality and reasoning behavior before tuning profiles.
2. Exercise a real edit, failed test, correction and diff in an isolated Git checkout. Expand adversarial coverage for directory rename races, escaped process groups, partial writes and crash recovery. Host subprocesses are unsandboxed.
3. Improve change attribution beyond registry writes, verify complete suites across edits, and enforce independent review of benchmark criteria. Planning and role selection depend on model cooperation. Concurrency is serialized per runtime only.
4. Replace extractive history excerpts with validated decision retention. Improve paging, large repository indexing, cancellation under load and model-specific token accounting. Add inference-server resource profiling and repeatable release CI across Python versions.
5. Revisit session identity binding, retention and migration before shipping v1. Run security review and final end-to-end demos. See README.md for exact commands.

## Follow-up validation

The developer's live Groq oss120 transcript demonstrated listing, reading and responding. The model inferred some inaccurate module responsibilities. The qwen27 session had padded root markers and HTTP 429 responses. The read-only listing now handles those markers. Live qwen27 retesting is outstanding. The revised smoke run listed the project but timed out on the next request. Direct file-listing prompts now require evidence, and purpose overviews require a successful nonempty read when files are present. This does not establish factual accuracy. 43 tests passed, Ruff and mypy passed, and the wheel was rebuilt.

The user’s Groq run created the palindrome module and five test cases. Fixed the runner dropping the active Python environment. The registry rerun selected .venv/bin/pytest and passed 49 tests, including the five cases and a credential isolation regression.

## Adaptive tool exposure

Local Ollama qwen3:0.6b, synthetic billing.py with one calculate_total definition. Before optimization the first response took 59.65 seconds, used 921 prompt tokens and did not call a tool. After adaptive exposure, a focused query schema, explicit evidence formatting and disabling reasoning for smoke, three consecutive trials cited billing.py:1. Each used 171 + 80 input tokens. Combined provider times were 4.42, 5.11 and 3.33 seconds. This is one small fixture with varying cache state, not a general performance guarantee.

Offline HTTP capture for oss120 and qwen27 compared compact serialized [messages, tools] sizes against the original shared prompt. Greeting 5531 → 294 bytes, definition lookup 5584 → 499, edit and test 5576 → 2754. No paid provider request. Measure actual tokens and multi-step completion rates on live hosted tasks separately.

## Rate limits and terminal UI

Implemented bounded chat retries, a Rich countdown, terminal tables, approval panels, Markdown answers and verification-aware session recovery. 72 tests passed in the full noninteractive run. 14 recovery and terminal tests also passed under foreground terminal job control. A timed simulated 429 with a two-second Retry-After recovered in 2.04 seconds. Confirmed the earlier calculator session displays checks passed without changing the stored transcript. Built and installed the wheel offline in an isolated environment. Live provider throttling was not induced.

## Native Ollama CPU trial

On this two-core CPU a single qwen3:0.6b add-function file request took 63.53 seconds and 1,170 input tokens across two compatible API turns. The native warm run took 5.63 seconds and 84 input tokens, including one model turn and a local write receipt. Loading and cache conditions differed. The timing is illustrative. The bundled config now selects smoke. Existing personal profiles retain their settings.

A three-file calculator trial wrote all files but generated tests that exercised arithmetic directly and an invalid command proposal. Commands were disabled for the trial. Focused Python generation now checks syntax and matching sibling imports for test_NAME.py, with one retry. Inspect the assertions and verify the proposed command. Large multi-file tasks can still take minutes or fail on sub-billion-parameter models.
