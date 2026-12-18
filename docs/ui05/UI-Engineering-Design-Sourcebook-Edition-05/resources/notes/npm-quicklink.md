# quicklink · 3.0.2

Faster subsequent page-loads by prefetching in-viewport links during idle time

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view quicklink@3.0.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact quicklink@3.0.2`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17 || ^18 || ^19", "react-dom": "^16.8.0 || ^17 || ^18 || ^19"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://getquick.link/) · [Distribution](https://registry.npmjs.org/quicklink/-/quicklink-3.0.2.tgz) · [Repository terms](https://raw.githubusercontent.com/GoogleChromeLabs/quicklink/main/LICENSE)
