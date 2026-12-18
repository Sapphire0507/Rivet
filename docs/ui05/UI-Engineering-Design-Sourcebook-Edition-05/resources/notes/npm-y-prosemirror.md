# y-prosemirror · 1.3.7

Prosemirror bindings for Yjs

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view y-prosemirror@1.3.7 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact y-prosemirror@1.3.7`. Check required build scripts separately. Peer constraints: `{"yjs": "^13.5.38", "y-protocols": "^1.0.1", "prosemirror-view": "^1.9.10", "prosemirror-model": "^1.7.1", "prosemirror-state": "^1.2.3"}`. Runtime constraints: `{"npm": ">=8.0.0", "node": ">=16.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/yjs/y-prosemirror#readme) · [Distribution](https://registry.npmjs.org/y-prosemirror/-/y-prosemirror-1.3.7.tgz) · [Repository terms](https://raw.githubusercontent.com/yjs/y-prosemirror/master/LICENSE)
