# react-helmet-async · 3.2.0

Thread-safe Helmet for React 16–18, with native support for React 19+

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view react-helmet-async@3.2.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-helmet-async@3.2.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.6.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/staylor/react-helmet-async#readme) · [Distribution](https://registry.npmjs.org/react-helmet-async/-/react-helmet-async-3.2.0.tgz) · [Repository terms](https://raw.githubusercontent.com/staylor/react-helmet-async/main/LICENSE)
