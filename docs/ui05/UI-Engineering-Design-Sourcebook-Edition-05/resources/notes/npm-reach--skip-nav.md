# @reach/skip-nav · 0.18.0

Skip navigation links for screen reader and keyboard users.

**Decision** — Compose a trigger and content under one state owner. Check portal target, Escape, focus return and SSR IDs.

**Entry points to inspect** — Inspect public entries with `npm view @reach/skip-nav@0.18.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @reach/skip-nav@0.18.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || 17.x", "react-dom": "^16.8.0 || 17.x"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native dialog or details. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/reach/reach-ui#readme) · [Distribution](https://registry.npmjs.org/@reach/skip-nav/-/skip-nav-0.18.0.tgz) · [Repository terms](https://raw.githubusercontent.com/reach/reach-ui/dev/LICENSE)
