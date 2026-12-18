# @vitejs/plugin-vue · 6.1.1

The official plugin for Vue SFC support in Vite.

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — Inspect public entries with `npm view @vitejs/plugin-vue@6.1.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"vue": "^3.2.25 || ^3.6.0-rc.15", "vite": "^5.0.0 || ^6.0.0 || ^7.0.0 || ^8.0.0"}`. Runtime constraints: `{"node": "^20.19.0 || >=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/vitejs/vite-plugin-vue/tree/main/packages/plugin-vue#readme) · [Distribution](https://registry.npmjs.org/@vitejs/plugin-vue/-/plugin-vue-6.1.1.tgz) · Repository terms unresolved.
