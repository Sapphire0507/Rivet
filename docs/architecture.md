# Decisions and roadmap

See the [19 December runtime update](improvements/RUNTIME_UPDATE.md) for the latest scheduling, command isolation, local MCP, memory and verification behavior. Earlier release notes below describe the initial preview.

Target Python 3.12+ on Linux. Use asyncio, HTTPX for streaming transport, Pydantic for strict input boundaries, argparse for the CLI and SQLite for durable checkpoints. Keep provider data out of execution policy. The gateway shares transport and retry handling across OpenAI-compatible endpoints and native Ollama. Native Ollama constrains one action per generation with JSON Schema. The local creation helper narrows explicit file requests in output-budgeted groups. All proposed actions still pass through Registry validation and approval. Explicit profile selection avoids fallback surprises.

## Runtime control and evidence

CLI and desktop agent mode enter Runtime through the same workspace policy. The Linux directory lease serializes cooperating runs. State contains a Work record per objective. The agent projects relevant schemas through Exposure, executes through Registry and records observed operation numbers, failure categories and next actions. A proposal may cite observations but cannot set verification status. The latest applicable command outcome and unresolved requirements govern assessment. Ask mode bypasses this action loop.

Store saves the record with the transcript in SQLite. A pending operation is checkpointed before dispatch. Check the actual files after interruption. Questions suspend the objective until a user message arrives. Compaction retains prior user requirements or raises a budget error. Separate tables store workspace notes and comparison results. The desktop requests these on demand. See [trust boundaries](improvements/SECURITY.md) and [remaining work](improvements/IMPLEMENTATION_REPORT.md).

## Original build sequence

Build in dependency order. Gate changes with Ruff, mypy, pytest and mock HTTP, then test installed endpoints separately. Keep typed modules small, inject approval and provider interfaces, use temporary workspaces for tests and never log message bodies.

0. Inspect host and record decisions.
1. Normalize complete and streamed replies. Distinguish incomplete streams, missing keys, rate limits and unavailable models.
2. Anchor operations at directory descriptors. Validate before permission checks. Treat approved subprocesses as host code.
3. Iterate serially with bounded calls, plans and failure feedback.
4. Checkpoint at turn boundaries. Budget recent complete turns and retrieve indexed snippets.
5. Compare Git state and record verification evidence. Failed checks require correction.
6. Delegate sequentially with isolated histories, common policy and shared budgets.
7. Repeat fixed tasks in separate fixtures and measure each configured identity.
8. Review security, package and exercise the installed command.

Risks include prompt injection, secret disclosure, unbounded subprocess trees, stale writes, unsupported model templates, incomplete calls, context overflow and accidental replay after interruption. Protect control state outside the target project. Use an isolated OS environment for untrusted repositories.

Groq references: [compatibility](https://console.groq.com/docs/openai), [reasoning](https://console.groq.com/docs/reasoning), [tool support](https://console.groq.com/docs/tool-use/overview), [Qwen preview](https://console.groq.com/docs/model/qwen/qwen3.8-27b). GPT-OSS profiles use low/medium/high and serial calls. Qwen also accepts none/default and supports parallel requests. Dispatch stays serial. Check account availability via /models before benchmarking.

## Prompt construction

Expose a stable, ordered working set during an ordinary turn. Defer specialized tools until explicitly loaded. Keep validation and approvals in the registry. Strip schema titles without dropping validation fields. Derive a model-facing view from the transcript, retaining original call IDs and results for recovery. A standalone symbol lookup can finish with just the request and bounded matching lines. Focused phases can change the tool prefix, and projected history can invalidate cache hits.

Design references include [Anthropic on deferred tools](https://www.anthropic.com/research/advanced-tool-use), [OpenAI on the Codex prompt prefix](https://openai.com/index/unrolling-the-codex-agent-loop/) and [Ollama’s compatible reasoning adapter](https://github.com/ollama/ollama/blob/main/openai/openai.go). No provider-specific tool search service is required.

## Recovery boundary

The gateway distinguishes HTTP 429 before consuming a response stream. The retry loop wraps only the chat call. Numeric and HTTP-date delays share a finite, per-request wait budget. Retry events flow to the session and UI, with transient ticks kept out of storage. Verification evidence and model narration have distinct outcomes. Current checks can supply a local fallback when the provider cannot complete narration. SQLite preserves failed attempts and the fallback reason.
