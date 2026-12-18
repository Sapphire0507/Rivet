# webpack · 5.113.0

Bundle modules and split browser assets across entry points.

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — Inspect public entries with `npm view webpack@5.113.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=10.13.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/webpack/webpack) · [Distribution](https://registry.npmjs.org/webpack/-/webpack-5.113.0.tgz) · Repository terms unresolved.
