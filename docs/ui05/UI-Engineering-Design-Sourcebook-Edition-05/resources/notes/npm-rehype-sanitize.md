# rehype-sanitize · 6.0.0

rehype plugin to sanitize HTML

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view rehype-sanitize@6.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact rehype-sanitize@6.0.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/rehypejs/rehype-sanitize#readme) · [Distribution](https://registry.npmjs.org/rehype-sanitize/-/rehype-sanitize-6.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/rehypejs/rehype-sanitize/main/license)
