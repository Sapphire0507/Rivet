# @codemirror/view · 6.44.3

DOM view component for the CodeMirror code editor

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view @codemirror/view@6.44.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://www.npmjs.com/package/@codemirror/view) · [Distribution](https://registry.npmjs.org/@codemirror/view/-/view-6.44.3.tgz) · Repository terms unresolved.
