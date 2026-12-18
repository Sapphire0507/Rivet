# lighthouse · 13.9.0

Automated auditing, performance metrics, and best practices for the web.

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view lighthouse@13.9.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact lighthouse@13.9.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=22.19"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/GoogleChrome/lighthouse#readme) · [Distribution](https://registry.npmjs.org/lighthouse/-/lighthouse-13.9.0.tgz) · [Repository terms](https://raw.githubusercontent.com/GoogleChrome/lighthouse/main/LICENSE)
