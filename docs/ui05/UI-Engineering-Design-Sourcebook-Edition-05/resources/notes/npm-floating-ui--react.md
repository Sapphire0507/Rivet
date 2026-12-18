# @floating-ui/react · 0.27.20

Floating UI for React

**Decision** — Compose a trigger and content under one state owner. Check portal target, Escape, focus return and SSR IDs.

**Entry points to inspect** — useFloating, offset, flip and shift

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @floating-ui/react@0.27.20`. Check required build scripts separately. Peer constraints: `{"react": ">=17.0.0", "react-dom": ">=17.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native dialog or details. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://floating-ui.com/docs/react) · [Distribution](https://registry.npmjs.org/@floating-ui/react/-/react-0.27.20.tgz) · [Repository terms](https://raw.githubusercontent.com/floating-ui/floating-ui/master/LICENSE)
