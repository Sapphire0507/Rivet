# How the pieces fit

1. **Route** from the 65-line [contract](AGENTS.md). Tier controls evidence overhead and risk controls verification.
2. **Decide** with one of the [skills](skills/index.md). A skill answers a cross-screen question. A [recipe](recipes/index.md) owns one screen journey and its acceptance cases.
3. **Implement** with a native [pattern](patterns/index.md), a [template](templates/index.md) or a checked package. Use [resource categories](resources/registry-index.md) only when the installed stack cannot solve the job.
4. **Inspect** via the [visual review loop](guides/visual-review.md), [standalone pages](examples/index.md) and [benchmarks](benchmarks/README.md). Findings change the implementation. A score never overrides a functional blocker.
5. **Maintain** by editing the source record and its note together. Rebuild route tables with python3 scripts/build_indexes.py and run python3 scripts/validate.py. Keep B01–B20 stable and append new IDs. Update evidence dates only after rechecking the underlying source.

The reference layer works without Node. Only the development test harness needs its own dependencies. No process indexes the host application or exports its data. The optional external link checker sends requests to public URLs. Agent-specific tools remain outside the runtime.
