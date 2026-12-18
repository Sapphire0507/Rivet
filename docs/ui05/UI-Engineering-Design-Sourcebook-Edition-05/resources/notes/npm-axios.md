# axios · 1.22.0

Promise based HTTP client for the browser and node.js

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view axios@1.22.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact axios@1.22.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://axios-http.com) · [Distribution](https://registry.npmjs.org/axios/-/axios-1.22.0.tgz) · [Repository terms](https://raw.githubusercontent.com/axios/axios/v1.x/LICENSE)
