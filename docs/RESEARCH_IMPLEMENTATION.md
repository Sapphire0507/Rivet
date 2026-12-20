# Research pack implementation

The pack describes a roadmap. This release applies runtime, safety and desktop changes. The Markdown sources and Word counterparts describe the same five tracks. Numbers below refer to those tracks.

## 1. Desktop review and navigation

Open Activity for measured model steps, time including waits, tool time including approvals, recovery time (a subset), estimated context sections and the last 24 write previews. Expanded events retain trace ID, sequence number, offered tools, protocol, reported usage and provider timings where available. Estimates use the profile's token approximation. Missing historic data is unavailable. A write preview represents the recorded operation, so later edits may differ. Very large diffs are bounded. Use Changes and Files to inspect current state.

Drag the inspector divider, use its arrow keys, or double-click to reset it. Project switching retains unsent drafts in process memory by workspace. Closing the app clears them. In Sessions, choose Compare sessions and pick two rows. Right-click a session and choose Branch conversation to copy conversational history. The new branch shares files but starts with fresh operations, checks and approvals. The original session remains available. Branching is not a filesystem snapshot.

## 2. Local inference and 3. Runtime architecture

Models exposes a per-model choice persisted by Desktop. Constrained JSON is the default. For a configured CLI profile set `ollama_protocol = "native"` in its model table to opt in. Set it to `"json"` to switch back. Use `stream_artifacts = true` for supported Ollama coder profiles. Automatic detection enables streamed Python drafts for Qwen2.5 Coder 3B. These settings do not install models.

The native adapter maps call IDs back to tool names, collects streamed argument fragments, validates complete envelopes and passes calls to the same serial registry. Indexed fragments must agree on their function name. Missing mandatory calls or invalid native calls can switch the current gateway back to JSON. The configured preference remains unchanged. A protocol choice is not a capability certification.

For a focused Python write, the harness can own the destination and accept raw source. Streaming buffers are request-local, bounded and never written as partial source. A failed syntax check on a longer Python document can request a seven-line replacement. Rivet joins this with the untouched prefix and suffix and reruns normal validation before applying it. The existing bounded recovery loop remains. On truncation or cancellation Rivet can retain a compilable prefix in session state at a named Python function or class boundary. Recovery checks the prefix digest and expected declaration before joining and validating source. This does not guarantee semantic correctness. Treat the session database as private source code.

## 4. Model evaluation

The [paired trials](benchmarks/PROTOCOLS.md) cover a narrow two-file workload. Qwen 3B and Gemma E2B remain coding and general baselines. No downloads, background model swaps, automatic fine-tuning or changes to global Ollama defaults. Larger comparison suites, Qwen3.5 and Granite evaluations, context/thread sweeps and training decisions need independent evidence.

## 5. Trust, operations and storage

| Source | Authority and boundaries |
| --- | --- |
| Built-in runtime | Registry validates offered calls and applies workspace policy. Only the human-facing interface can request recovery. |
| User-installed configuration | A configured provider receives model context. An enabled local MCP program can have host privileges. Enable only trusted programs. |
| Workspace content | Source, instructions, imported Markdown, command output and stored memories can contain misleading instructions. None can grant approval or change policy. |
| Remote input | Search results and inference output are untrusted. Tools still run locally under local policy. No new remote execution listener is installed. |

Model suggestions are not authorization. File-write approval covers the displayed request or approved run scope. Command isolation is shown separately. Shell commands and extensions can change files outside the write journal. Treat host mode as privileged.

An existing unversioned SQLite database gets a private sibling backup before migration to version 1. Newer versions are refused. Keep backups private and remove unneeded copies deliberately. The journal records the workspace, session, operation ID, paths, expected hashes and original text for pending writes. A normal completion drops the recovery payload. A crash may leave sensitive originals in the user database. This does not provide encryption or secure deletion.

When a pending write appears, inspect the listed files and choose Later, Keep files, or Undo write. Undo takes the workspace lease, checks policy and validates every current hash before restoring files. A later conflicting change blocks undo. Recovery can be retried after a second interruption. Batches are not filesystem-atomic. Only registry file writes and edits are covered. Deletes, moves, external commands and power-loss durability remain outside this mechanism. Restoring files invalidates assumptions from past runs. Rerun tests after recovery.

Run `rivet support-bundle` from a trusted directory for a local, private ZIP of allowlisted runtime and database health fields. It excludes source, prompts, environment variables, keys, provider addresses and raw logs. It refuses to overwrite an existing file. Nothing is uploaded.

## Validation and remaining tracks

Runtime tests cover fragmented calls, interrupted streams, schema rejection, permission paths, crash recovery, conflicts, backups, repair boundaries and diagnostics. Desktop's fixture covers the write preview, session comparison, branching, inspector resizing, responsive layouts and accessibility. The packaged Linux app was also opened on a private virtual display to inspect native WebKit rendering. Only the fixture drove interactive flows.

## Desktop and runtime additions

Board groups real session states. Use the workspace picker to switch roots or open a project read-only. Each run has one active root. Read-only mode restricts tools but does not hide source from the selected inference provider. Layout presets and file tabs help restore context. HTML previews disable scripts and external loading. Use a real browser to test interactive behavior. Changes separates staged and unstaged reviews. Restoring a file replaces working content with its index version after preview and confirmation. Save unrelated edits first.

Linux subprocesses use process limits for CPU, address space, file size and process count. The process count limit applies to the user. Optional workspace size monitoring samples disk usage and can miss transient spikes. Use OS quotas for hard aggregate limits.

## Optional worker and extensions

Run workers under a dedicated Linux account with Bubblewrap and local Ollama. Use a separate project directory outside the account's configuration and state directories. Configure a restricted SSH key with a forced command such as `restrict,command="/opt/bin/rivet worker /srv/worktree"`. Verify the host key independently. Run `rivet remote HOST_ALIAS` with an existing SSH configuration. This transports newline-delimited Desktop protocol messages over SSH. Send `{"protocol":1,"action":"home","request":"1"}` first. Keep stdin open while waiting for responses and approvals. Only use trusted clients as they can approve operations. No network listener is added. The worker test exercises local stdio and rejected requests. Remote infrastructure and authentication need deployment-specific testing.

For signed MCP scripts place trusted publisher identities in `~/.config/rivet/allowed_signers` in OpenSSH allowed-signers format. Review publisher keys independently. Sign the exact manifest bytes in namespace `rivet-mcp` and distribute manifest.json, manifest.json.sig and server.py together. Use `rivet extension install /absolute/path/manifest.json` then explicitly enable the reviewed version. The signed hash pins the script. A trusted signature cannot establish that a program behaves safely. Review tool and resource permissions before enabling. See tests/test_release.py for the manifest fixture.

## Release checks

Use `desktop/check-release.sh` with the Linux native SDK loaded, Python development environment, uv, Node dependencies and Chromium installed. The check builds and validates a package without replacing an installation.

| Component | Verified environment | Coverage |
| --- | --- | --- |
| Python | 3.15.2 on Ubuntu 26.04.1 x86_64 | 167 tests and clean wheel import |
| Desktop | Linux Tauri and WebKit, KDE launchers | Native startup, isolated handshake, Chromium walkthrough and accessibility scan |
| Worker | Bubblewrap 0.11.1 | Local protocol checks only |
| Ollama | 0.40.15, Qwen2.5 Coder 3B Q5_K_M | One paired two-file smoke test |

JSON passed in 26.22 seconds using 175 reported tokens. Native needed fallback and passed in 51.47 seconds using 553 tokens. This single pair supports keeping the existing default for now. It does not establish general model performance. Other operating systems remain unverified.
