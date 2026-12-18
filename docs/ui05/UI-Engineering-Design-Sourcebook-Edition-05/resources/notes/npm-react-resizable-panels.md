# react-resizable-panels · 4.27.5

Adjustable split panes for inspector and editor layouts.

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view react-resizable-panels@4.27.5 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-resizable-panels@4.27.5`. Check required build scripts separately. Peer constraints: `{"react": "^18.0.0 || ^19.0.0", "react-dom": "^18.0.0 || ^19.0.0", "@types/react": "^18.2.6 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react-resizable-panels.vercel.app/) · [Distribution](https://registry.npmjs.org/react-resizable-panels/-/react-resizable-panels-4.27.5.tgz) · [Repository terms](https://raw.githubusercontent.com/bvaughn/react-resizable-panels/main/LICENSE.md)
