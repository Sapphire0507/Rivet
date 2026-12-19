# Baseline · 132b387 · 18 December 2026

The checkout was clean. STATUS.md describes an earlier, pre-Git snapshot. README.md and pyproject.toml describe a Linux Python package with HTTPX, Pydantic, keyring, Rich, regex and prompt-toolkit. The CLI entry point is rivet.cli:main. The React client builds separately. No automatic commit or reset.

## Execution trace and findings

1. cli.py and console.py select profiles. desktop/src-tauri/src/main.rs starts rivet.desktop over private JSON lines. The Workbench connects through runtime.ts and a Zustand event buffer. Ask streams directly, bypassing Runtime and all action guarantees.
2. runtime.py holds a per-instance asyncio lock, builds a workspace Registry and calls Agent.run. Recursive delegation creates a separate transcript and shares checks and counters sequentially. There is no cross-process workspace lock or durable scheduler.
3. agent.py, inspection.py and local_steps.py infer objectives from English patterns, select restricted schemas and drive plan, create, check and feedback turns. A 768-token output profile selects one file by integer division. A second rejected draft ends creation. Verification correction is counted across the saved session. Explicit tool evidence guards exist for some tasks only.
4. gateway.py, discovery.py and ollama.py separate transport, catalog and JSON action decoding. Discovered profiles use defaults and model-name heuristics, not capability probes. retry.py handles bounded transport waits separately from invalid model output.
5. tools.py validates arguments and permissions. exposure.py offers adaptive subsets but load_tools exposes all remaining schemas. project.py runs approved Git inspection. workspace.py uses directory-relative operations and stale read comparisons. Batch rollback is best effort. process.py controls host subprocesses with timeouts. Arbitrary host effects escape the registry change set. Command approval is no isolation boundary.
6. memory.py stores workspace-scoped JSON snapshots in SQLite, discards torn tool exchanges on restore and reuses file terms by inode, size and timestamp. Ranking uses term intersection. context.py projects bounded excerpts. The estimator divides serialized byte length by three. Trimming can drop recent user instructions. Excerpts lack source validation and there is no independent durable fact store.
7. The desktop bridge serializes work and handles stop and approvals separately. One worker per window means multiple windows can still race. Existing views and Edition 05 references are indexed in docs/ui. The activity inspector renders a bounded tail. evaluate.py uses Python microprojects and tests use deterministic providers. These cannot establish quality across real local models.

## Baseline commands

- Full pytest collection stopped at tests/test_rivet_test_example.py because rivet_test_example is absent. Ruff reported I001 in the same file. Preserve this independent fixture.
- pytest -q tests --ignore=tests/test_rivet_test_example.py passed 109 tests in 5.05 s. mypy rivet passed 28 modules.
- python -m build --wheel --no-isolation, npm run build and the desktop fixture journey passed. Browser and provider fixtures isolated from the desktop wallet. No live model inference measured.
