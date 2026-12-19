# Rivet harness engineering · first increment

See the [19 December runtime update](RUNTIME_UPDATE.md) for the latest scheduling, command isolation, local MCP, memory and verification behavior. Earlier release notes below describe the initial preview.

The [audit](REPOSITORY_AUDIT.md) describes the original checkout. The [research notes](RESEARCH_NOTES.md), [design](ARCHITECTURE_PROPOSAL.md) and [roadmap](IMPLEMENTATION_ROADMAP.md) explain sequencing. This increment prioritizes one observable, recoverable agent run. The full platform remains in development.

## Changes and gaps by phase

| Phase | Working behavior | Remaining work |
| --- | --- | --- |
| 0 | Recorded baseline at 132b387, replayed existing tests and reviewed external approaches. | Fix the unrelated missing example module before claiming a green repository. |
| 1 | Extended the serial plan and checklist loop with objective state, numbered observations, referenced decisions and hypotheses, clarification with resume, failure categories, repeated-operation detection and bounded syntax feedback. | English intent rules can miss requests or misclassify an optional action. References establish an operation occurred, never that a conclusion follows. No general proof of every requirement. |
| 2 | Preserves omitted user instructions, records a bounded summary, supports per-profile estimation and adds workspace notes, hashed ranges and Python symbol maps. | Exact tokenizers, multilingual semantic retrieval, memory conflict resolution, expiry and automatic provenance revalidation remain open. |
| 3 | Existing Registry now supports targeted discovery, bounded guidance, JSON inspection, environment and hardware checks, file hashing and project maps. | Executable extensions, lifecycle hooks and MCP need separate trust and transport work. |
| 4 | Adaptive local creation can group named files automatically. Added model residency inspection and paired localhost trials. | No automatic routing, live capability calibration, load scheduler or broad model-quality evaluation. A two-file minimum can exceed small output windows. |
| 5 | Added an advisory workspace lease, pending operation checkpoints and masking. See [security](SECURITY.md). | No isolated execution, persistent process supervisor, crash-atomic multi-file transaction, Git worktree manager or guaranteed secret detection. |
| 6 | Existing sequential delegation remains. Events identify agent and objective. | No concurrent scheduler, shared artifact protocol or agent mailbox. A lease alone cannot resolve conflicting edits. |
| 7 | Extended the existing desktop with activity filtering, runtime resources, memory review and deletion, schemas, skills, project map, Ollama residency and trial history. | Full context editing, agent fleet controls and extension administration are deferred. |
| 8 | Built wheel, frontend, native release and standalone archive. Validated a temporary Linux installation and both desktop entries. | Native window behavior on a real desktop and upgrades of existing installations remain untested in this pass. |

## Measured local comparison

Each profile received the same two-file request twice per mode in alternating order. The harness checked actual contents independently of the model answer. Times include loading and are sensitive to cache state. These are development measurements before final denial handling changes.

| Model | Mode | Passed | Tool calls per trial | Reported tokens per trial | Elapsed seconds |
| --- | --- | --- | --- | --- | --- |
| [Qwen3 0.6B](qwen-paired.jsonl) | Single | 2/2 | 2 | 344 | 9.067, 2.137 |
| Qwen3 0.6B | Batch | 2/2 | 1 | 193 | 5.837, 3.958 |
| [LFM 2.5 350M](lfm-paired.jsonl) | Single | 0/2 | 2 | 356 | 7.318, 2.391 |
| LFM 2.5 350M | Batch | 0/2 | 1 | 195 | 3.473, 2.423 |

Qwen used about 44% fewer tokens. LFM still failed the content check despite invoking tools. Eight short trials cannot establish a latency or general coding-quality improvement. Process peak memory measures the harness process high-water mark and excludes Ollama.

## Validation

* 117 tests passed with `pytest -q tests --ignore=tests/test_rivet_test_example.py`. The baseline had 109. Full collection fails on the missing rivet_test_example import. Ruff passes over the same scope. The excluded file also has a pre-existing import ordering finding. Mypy passed 32 runtime modules.
* Added cases include three successive syntax errors before one approved write, resumable questions, loop limits, denial, evidence scope, skill traversal, secret masking, context pressure, workspace lease contention, implicit batching and trial persistence. Two existing tests explicitly disable batching to retain single-write coverage.
* The isolated desktop fixture exercised the [activity view](trace.png), [resources](resources.png) and [comparison history](usage.png) across layouts. The automated journey reported zero issues after fixing keyboard access to schema output. Screenshots contain fixture data. The original Edition 05 checksum manifest passed.
* The packaged runtime imported its own dependencies and completed the workbench handshake in an isolated home with wallet access disabled. The installed KDE copy in the user's home was left unchanged.

Next, characterize larger multi-file repairs with missing or conflicting requirements. Add tokenizer calibration and recovery tests for interrupted mutations before allowing concurrent writes.
