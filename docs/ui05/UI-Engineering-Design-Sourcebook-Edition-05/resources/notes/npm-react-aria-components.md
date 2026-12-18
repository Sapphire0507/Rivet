# react-aria-components · 1.23.0

A library of styleable components built using React Aria

**Decision** — Compose a trigger and content under one state owner. Check portal target, Escape, focus return and SSR IDs.

**Entry points to inspect** — Inspect public entries with `npm view react-aria-components@1.23.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-aria-components@1.23.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17.0.0-rc.1 || ^18.0.0 || ^19.0.0-rc.1", "react-dom": "^16.8.0 || ^17.0.0-rc.1 || ^18.0.0 || ^19.0.0-rc.1", "@types/react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native dialog or details. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/adobe/react-spectrum#readme) · [Distribution](https://registry.npmjs.org/react-aria-components/-/react-aria-components-1.23.0.tgz) · [Repository terms](https://raw.githubusercontent.com/adobe/react-spectrum/main/LICENSE)
