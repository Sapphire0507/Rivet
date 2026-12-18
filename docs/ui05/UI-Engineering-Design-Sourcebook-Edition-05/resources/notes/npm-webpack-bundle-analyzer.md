# webpack-bundle-analyzer · 5.4.3

Webpack plugin and CLI utility that represents bundle content as convenient interactive zoomable treemap

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view webpack-bundle-analyzer@5.4.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact webpack-bundle-analyzer@5.4.3`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 20.9.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/webpack/webpack-bundle-analyzer) · [Distribution](https://registry.npmjs.org/webpack-bundle-analyzer/-/webpack-bundle-analyzer-5.4.3.tgz) · [Repository terms](https://raw.githubusercontent.com/webpack/webpack-bundle-analyzer/main/LICENSE)
