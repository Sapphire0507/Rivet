# shiki · 4.6.1

A beautiful Syntax Highlighter.

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view shiki@4.6.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact shiki@4.6.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/shikijs/shiki#readme) · [Distribution](https://registry.npmjs.org/shiki/-/shiki-4.6.1.tgz) · [Repository terms](https://raw.githubusercontent.com/shikijs/shiki/main/LICENSE)
