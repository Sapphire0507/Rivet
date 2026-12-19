# Rivet runtime update · 19 December 2026

## Reproducing the expense-tracker failures

Start a fresh agent session in a disposable project. Ask for a functional Python application inside a new directory called `demo/`, specify a list of files as bullets such as `- README.md for documentation`, and include “Run the tests. Do not modify anything outside demo/.” Inspect the proposed file paths and command working directory before approval.

The original run used bare filenames, imported nonexistent functions, accepted empty methods and tried a missing interpreter repeatedly. The following checks now run in the shared CLI and desktop runtime.

* Recognized directory constraints qualify plan paths. The registry checks modifications, batch entries, moves and command working directories. Scoped commands use Bubblewrap. File tools can still read elsewhere in the approved workspace. Natural language is ambiguous. Check paths in the approval preview.
* For scoped or explicitly functional projects, Python syntax and targeted AST checks catch common empty bodies, unconditional assertions, bare assertRaises, missing sibling functions and simple minimum test counts. Writes are read back before completion. Short function signatures inform subsequent generations. Dynamic exports, aliases, parameterized tests, mocks, abstract methods and intentional stubs can produce false positives or omissions.
* The desktop resolves missing python to python3. Scoped local Python creation can issue an approved unittest or pytest command without another inference. Failed checks stay visible. Corrective writes invalidate stale verification and schedule another check. Empty suites fail. Recognized numbered CLI examples require distinct successful script commands with output. Exit codes alone cannot prove application correctness.
* Rerun follow-ups preserve the objective and checklist. Repeated identical command failures stop early. Ollama length failures retain reported usage and can increase the retry output reserve to half the context. Four or more recent batch observations with fewer than half succeeding favor single writes for that profile in that workspace. Explicit batching remains available. Session budgets are finite.

## Desktop and CLI controls

Open **Settings → Inspect runtime**. Settings for normal launches are saved in the user configuration directory in runtime.json. Explicit config files bypass that overlay. Desktop adjustments under a custom config last for the process. Configured Bubblewrap enforcement cannot be toggled off through the UI.

**Parallel review.** Ask “Use parallel_review to have one reviewer inspect error handling and another inspect tests. Summarize their evidence.” The provider must support tool use. The coordinator can schedule two to four assignments, limited by the worker setting, remaining iterations and calls. Children receive independent histories, a task and optional reference paths. Their file tools are read-only across the selected workspace. Reference paths are guidance. The parent records lifecycle events and receives bounded unverified answers. Cancellation stops the group. Existing delegation handles sequential execution. There is one writer per workspace. Multiple Ollama requests may queue at the server.

**Execution.** Select isolation for unscoped commands as needed. Commands in recognized restricted directories always use it. Linux requires /usr/bin/bwrap and working user namespaces. See [security boundaries](SECURITY.md).

**MCP.** Register an absolute path to a trusted Python script, save it disabled, enable it and inspect it. An empty allowlist permits discovery only. Edit tool names and resource URIs individually, then enable again. Each request requires separate approval. The client follows the [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle) and [stdio transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports). Each transaction starts a fresh isolated interpreter. The script must use newline-delimited JSON-RPC on standard I/O and available system Python dependencies. Remote transports, OAuth, arbitrary launch commands, persistent state and paginated discovery beyond the first page are outside this implementation.

An example for an explicit trusted CLI config follows. Replace the script path and allowlists with values from a server you trust. Omit auth_env when unused.

```toml
[mcp.reference]
script = "/absolute/path/to/server.py"
enabled = true
tools = ["lookup"]
resources = ["docs://index"]
auth_env = "RIVET_MCP_REFERENCE"
```

**Memory.** Search notes by terms or source. Review confidence, revision and provenance before confirming a note. Edit and confirm to replace its body. Invalidate to exclude it from normal search. Revisions shows prior text. Deleting a record removes the stored revisions too. Agent changes require approval and reset confirmation. Agent notes can include confidence and an expiry in days. Ranking uses keyword matches, confirmation, recency and confidence within the workspace. Working state lives in sessions. Episodic, semantic, procedural and project notes are retrieved on demand. This is lexical retrieval without embeddings.

## Validation and limits

The [new tests](../../tests/test_harness.py) exercise scoped execution, real temporary Python tests, correction and rerun, local stdio MCP, memory, cancellation, shared budgets, profile adaptation, empty suites, truncated usage and desktop settings. The [desktop fixture](runtime-settings.png) exercised the settings and activity views. A [live paired trial](qwen-release.jsonl) of Qwen3 0.6B passed both two-file checks. Single writes took 344 tokens and 14.302 seconds. Batching took 193 tokens and 7.576 seconds. The single pair includes load effects. This does not predict large-project performance. The expense tracker itself was neither regenerated nor changed.

Remaining platform work includes simultaneous isolated writers with merge resolution, durable distributed queues, process resource quotas, full JSON Schema interoperability, broader model calibration and comprehensive semantic verification.
