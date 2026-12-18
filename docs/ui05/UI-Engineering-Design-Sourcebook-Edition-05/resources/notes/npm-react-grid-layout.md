# react-grid-layout · 3.1.0

A draggable and resizable grid layout with responsive breakpoints, for React.

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view react-grid-layout@3.1.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-grid-layout@3.1.0`. Check required build scripts separately. Peer constraints: `{"react": ">= 16.3.0", "react-dom": ">= 16.3.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/react-grid-layout/react-grid-layout) · [Distribution](https://registry.npmjs.org/react-grid-layout/-/react-grid-layout-3.1.0.tgz) · [Repository terms](https://raw.githubusercontent.com/react-grid-layout/react-grid-layout/master/LICENSE)
