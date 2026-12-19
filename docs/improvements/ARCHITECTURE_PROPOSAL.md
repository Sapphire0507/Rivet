# Incremental runtime design

Keep Runtime as executor and Registry as the authority. Add a typed working record to State, persisted through asdict and restored with backward-compatible defaults. Separate observed execution from proposed plans. Record sanitized tool metadata, status and recovery decisions without copying tool bodies into events. Bound retries per objective. Explicit denial, cancellation and budget exhaustion override automatic recovery.

Expose clarification as a suspended tool call with a separate response channel. A human response supplies information only. It cannot grant execution permission. Retain the existing approval gate. Use the same registry to describe and invoke tools. Extend the existing Activity inspector for failure and evidence detail, with keyboard controls and bounded rendering per docs/ui/DESIGN.md. Use Edition 05 B09 and B37 for trace and consent decisions.

Introduce scoped memory and symbol provenance before adding external capabilities. Isolate process ownership before concurrency. Use durable operation IDs and workspace leases before cross-process scheduling. External tools must eventually declare effects and route through approved adapters. Defer arbitrary code loading until containment tests exist.
