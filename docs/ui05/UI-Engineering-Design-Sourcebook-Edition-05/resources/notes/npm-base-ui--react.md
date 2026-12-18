# @base-ui/react · 1.9.0

Base UI is a library of headless ('unstyled') React components and low-level hooks. You gain complete control over your app's CSS and accessibility features.

**Decision** — Compose a trigger and content under one state owner. Check portal target, Escape, focus return and SSR IDs.

**Entry points to inspect** — Dialog.Root and Dialog.Popup from the dialog subpath

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @base-ui/react@1.9.0`. Check required build scripts separately. Peer constraints: `{"react": "^17 || ^18 || ^19", "date-fns": "^4.0.0", "react-dom": "^17 || ^18 || ^19", "@date-fns/tz": "^1.2.0", "@types/react": "^17 || ^18 || ^19"}`. Runtime constraints: `{"node": ">=14.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native dialog or details. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://base-ui.com) · [Distribution](https://registry.npmjs.org/@base-ui/react/-/react-1.9.0.tgz) · [Repository terms](https://raw.githubusercontent.com/mui/base-ui/master/LICENSE)
