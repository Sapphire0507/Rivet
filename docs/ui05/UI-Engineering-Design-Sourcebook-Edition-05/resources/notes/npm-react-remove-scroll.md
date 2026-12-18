# react-remove-scroll · 2.7.2

Disables scroll outside of `children` node.

**Decision** — Check computed role, name and focus order in context. Compare automated output with a complete keyboard journey.

**Entry points to inspect** — Inspect public entries with `npm view react-remove-scroll@2.7.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-remove-scroll@2.7.2`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0 || ^19.0.0-rc", "@types/react": "*"}`. Runtime constraints: `{"node": ">=10"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native controls and manual inspection. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/theKashey/react-remove-scroll#readme) · [Distribution](https://registry.npmjs.org/react-remove-scroll/-/react-remove-scroll-2.7.2.tgz) · [Repository terms](https://raw.githubusercontent.com/theKashey/react-remove-scroll/master/LICENSE)
