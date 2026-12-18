# yjs · 13.6.33

Shared Editing Library

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view yjs@13.6.33 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact yjs@13.6.33`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"npm": ">=8.0.0", "node": ">=16.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://docs.yjs.dev) · [Distribution](https://registry.npmjs.org/yjs/-/yjs-13.6.33.tgz) · [Repository terms](https://raw.githubusercontent.com/yjs/yjs/main/LICENSE)
