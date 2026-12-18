# prismjs · 1.30.0

Lightweight, robust, elegant syntax highlighting. A spin-off project from Dabblet.

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view prismjs@1.30.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact prismjs@1.30.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=6"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/PrismJS/prism#readme) · [Distribution](https://registry.npmjs.org/prismjs/-/prismjs-1.30.0.tgz) · [Repository terms](https://raw.githubusercontent.com/PrismJS/prism/v2/LICENSE)
