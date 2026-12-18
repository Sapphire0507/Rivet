# lazysizes · 5.3.2

High performance (jankfree) lazy loader for images (including responsive images), iframes and scripts (widgets).

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view lazysizes@5.3.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact lazysizes@5.3.2`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/aFarkas/lazysizes#readme) · [Distribution](https://registry.npmjs.org/lazysizes/-/lazysizes-5.3.2.tgz) · [Repository terms](https://raw.githubusercontent.com/aFarkas/lazysizes/gh-pages/LICENSE)
