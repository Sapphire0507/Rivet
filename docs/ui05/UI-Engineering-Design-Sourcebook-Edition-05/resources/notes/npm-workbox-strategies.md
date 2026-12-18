# workbox-strategies · 7.4.1

A service worker helper library implementing common caching strategies.

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view workbox-strategies@7.4.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact workbox-strategies@7.4.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/GoogleChrome/workbox) · [Distribution](https://registry.npmjs.org/workbox-strategies/-/workbox-strategies-7.4.1.tgz) · [Repository terms](https://raw.githubusercontent.com/googlechrome/workbox/v7/LICENSE)
