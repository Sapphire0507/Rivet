# helmet · 9.0.0

help secure Express/Connect apps with various HTTP headers

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view helmet@9.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact helmet@9.0.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=22.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://helmet.js.org/) · [Distribution](https://registry.npmjs.org/helmet/-/helmet-9.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/helmetjs/helmet/main/LICENSE)
