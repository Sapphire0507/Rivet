# highlight.js · 11.13.0

Syntax highlighting with language autodetection.

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view highlight.js@11.13.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares BSD-3-Clause. Package marker BSD family. Repository marker BSD family. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://highlightjs.org/) · [Distribution](https://registry.npmjs.org/highlight.js/-/highlight.js-11.13.0.tgz) · [Repository terms](https://raw.githubusercontent.com/highlightjs/highlight.js/main/LICENSE)
