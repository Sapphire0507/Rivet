# react-dom · 19.3.1

React package for working with the DOM.

**Decision** — Compose a trigger and content under one state owner. Check portal target, Escape, focus return and SSR IDs.

**Entry points to inspect** — createRoot and hydrateRoot from react-dom/client

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-dom@19.3.1`. Check required build scripts separately. Peer constraints: `{"react": "^19.3.1"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native dialog or details. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react.dev/) · [Distribution](https://registry.npmjs.org/react-dom/-/react-dom-19.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/react/react/main/LICENSE)
