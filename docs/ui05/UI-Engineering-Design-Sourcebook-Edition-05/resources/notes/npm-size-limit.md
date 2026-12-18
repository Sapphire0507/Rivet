# size-limit · 14.3.0

CLI tool for Size Limit

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view size-limit@14.3.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact size-limit@14.3.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": "^22.19.0 || ^24.5.0 || >=26.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/ai/size-limit#readme) · [Distribution](https://registry.npmjs.org/size-limit/-/size-limit-14.3.0.tgz) · [Repository terms](https://raw.githubusercontent.com/ai/size-limit/main/LICENSE)
