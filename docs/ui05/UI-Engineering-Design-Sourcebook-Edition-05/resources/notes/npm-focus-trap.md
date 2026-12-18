# focus-trap · 8.2.6

Trap focus within a DOM node.

**Decision** — Check computed role, name and focus order in context. Compare automated output with a complete keyboard journey.

**Entry points to inspect** — Inspect public entries with `npm view focus-trap@8.2.6 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact focus-trap@8.2.6`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native controls and manual inspection. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/focus-trap/focus-trap#readme) · [Distribution](https://registry.npmjs.org/focus-trap/-/focus-trap-8.2.6.tgz) · [Repository terms](https://raw.githubusercontent.com/focus-trap/focus-trap/master/LICENSE)
