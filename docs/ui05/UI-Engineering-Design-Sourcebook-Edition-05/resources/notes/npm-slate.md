# slate · 0.147.11

A completely customizable framework for building rich text editors.

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view slate@0.147.11 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/ianstormtaylor/slate#readme) · [Distribution](https://registry.npmjs.org/slate/-/slate-0.147.11.tgz) · [Repository terms](https://raw.githubusercontent.com/ianstormtaylor/slate/main/License.md)
