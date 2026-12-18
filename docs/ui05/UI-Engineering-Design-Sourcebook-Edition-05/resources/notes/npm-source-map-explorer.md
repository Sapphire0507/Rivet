# source-map-explorer · 2.5.3

Analyze and debug space usage through source maps

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view source-map-explorer@2.5.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact source-map-explorer@2.5.3`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=12"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/danvk/source-map-explorer#readme) · [Distribution](https://registry.npmjs.org/source-map-explorer/-/source-map-explorer-2.5.3.tgz) · [Repository terms](https://raw.githubusercontent.com/danvk/source-map-explorer/master/LICENSE)
