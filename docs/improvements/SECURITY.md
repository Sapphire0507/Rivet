# Running Rivet safely

Use a disposable workspace for unfamiliar code. Review file paths, command arguments and diffs before allowing actions. Unscoped commands default to host execution under your account unless Bubblewrap is selected. A test runner can execute arbitrary repository code. Directory checks on file tools do not constrain subprocesses, network access or effects outside the workspace. Keep automatic approval off on unfamiliar projects.

## Trust boundaries

* Registry validates arguments and applies the configured permission policy. Loading a schema changes what the model can propose. It grants no rights. Clarification answers supply data only.
* Treat repository instructions, skills, saved notes, tool output, web results and model decisions as untrusted. Skills in skills/NAME/SKILL.md supply bounded text. There is no executable plugin loader. Prompt injection can still influence proposed actions. Review each approval.
* Rejected Python drafts return diagnostics before a write. Compilation checks syntax only. Verification commands provide evidence of a particular run. Review the command and its coverage before trusting it.
* The Linux directory lock coordinates cooperating runtime runs. It cannot stop another editor, a nonparticipating process or a subprocess. An interrupted operation can leave partial effects. Inspect the workspace and Git diff before retrying. Checkpoints are not filesystem snapshots.
* Use provider environment variables or explicit wallet controls. Never paste credentials into prompts or tracked files. Masking covers known configured values and common token shapes at selected boundaries. Unknown formats, encodings, field names, command output, prior databases and externally collected logs may expose secrets. Rotate exposed credentials. Protect the SQLite file and backups as source material. They contain plaintext history. Deleting a note does not scrub prior conversations or backups.
* Cloud inference transmits the selected context to the configured provider. Local inference still permits separately approved network tools. The paired test uses bundled Ollama profiles, a temporary workspace and approval restricted to the two expected output files. It can load a model and consume memory.

## Isolation and extensions

Recognized scoped commands and commands configured for Bubblewrap use separate namespaces, read-only /usr, private temporary storage and a writable mount for the working directory. No host fallback is attempted on sandbox failure. The working directory can still contain sensitive files, hard links and local endpoints. Commands can overwrite or delete its contents. Mount isolation provides no CPU, RAM or disk quota. Approved web tools and model requests are separate from command isolation.

Local MCP servers run in a fresh Bubblewrap process without the workspace mount. They receive a read-only Python script, system libraries and optionally one explicitly configured RIVET_MCP_* environment value as RIVET_MCP_TOKEN. Any authorized script can observe that credential. Keep scripts outside agent-writable directories. Registration alone does not grant invocation. Every connection checks external policy and requires approval. Tools and resource reads also need explicit allowlists. Verify arguments in the approval dialog. The client validates the RPC envelope and request structure. The server remains responsible for tool-specific argument semantics. Treat all replies as untrusted.

Parallel reviewers use separate read-only registries. They may inspect ordinary workspace files. Their outputs and saved transcripts can contain source material. The coordinator retains exclusive mutation authority. Memory revision history is plaintext until deletion. Invalidation and expiry suppress normal retrieval without erasing history.
