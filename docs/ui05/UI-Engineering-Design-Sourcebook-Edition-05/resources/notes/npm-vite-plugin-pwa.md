# vite-plugin-pwa · 2.0.0

Zero-config PWA for Vite

**Decision** — Profile cold and warm navigation separately. Attribute bytes or long tasks to one change and repeat on the same device.

**Entry points to inspect** — Inspect public entries with `npm view vite-plugin-pwa@2.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact vite-plugin-pwa@2.0.0`. Check required build scripts separately. Peer constraints: `{"vite": "^3.1.0 || ^4.0.0 || ^5.0.0 || ^6.0.0 || ^7.0.0 || ^8.0.0", "workbox-build": "^7.4.1", "workbox-window": "^7.4.1", "@vite-pwa/assets-generator": "^1.0.0 || ^2.0.0"}`. Runtime constraints: `{"node": ">=20.19.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — PerformanceObserver and browser traces. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/vite-pwa/vite-plugin-pwa#readme) · [Distribution](https://registry.npmjs.org/vite-plugin-pwa/-/vite-plugin-pwa-2.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/vite-pwa/vite-plugin-pwa/main/LICENSE)
