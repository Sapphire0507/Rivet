# @carbon/react · 1.123.0

React components for the Carbon Design System

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view @carbon/react@1.123.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @carbon/react@1.123.0`. Check required build scripts separately. Peer constraints: `{"sass": "^1.33.0", "react": "^16.8.6 || ^17.0.1 || ^18.2.0 || ^19.0.0", "react-is": "^16.13.1 || ^17.0.2 || ^18.3.1 || ^19.0.0", "react-dom": "^16.8.6 || ^17.0.1 || ^18.2.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/carbon-design-system/carbon#readme) · [Distribution](https://registry.npmjs.org/@carbon/react/-/react-1.123.0.tgz) · [Repository terms](https://raw.githubusercontent.com/carbon-design-system/carbon/main/LICENSE)
