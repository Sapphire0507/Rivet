# rollup-plugin-visualizer · 7.3.0

Visualize and analyze bundle sizes and module dependencies in Rollup, Rolldown, and Vite.

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view rollup-plugin-visualizer@7.3.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact rollup-plugin-visualizer@7.3.0`. Check required build scripts separately. Peer constraints: `{"rollup": "2.x || 3.x || 4.x", "rolldown": "1.x || ^1.0.0-beta || ^1.0.0-rc"}`. Runtime constraints: `{"node": ">=22"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/btd/rollup-plugin-visualizer) · [Distribution](https://registry.npmjs.org/rollup-plugin-visualizer/-/rollup-plugin-visualizer-7.3.0.tgz) · [Repository terms](https://raw.githubusercontent.com/btd/rollup-plugin-visualizer/master/LICENSE)
