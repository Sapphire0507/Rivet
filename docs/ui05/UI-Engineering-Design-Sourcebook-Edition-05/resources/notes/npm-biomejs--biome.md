# @biomejs/biome · 2.6.11

Biome is a toolchain for the web: formatter, linter and more

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — Inspect public entries with `npm view @biomejs/biome@2.6.11 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=14.21.3"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT OR Apache-2.0. Package marker Apache-2.0. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://biomejs.dev) · [Distribution](https://registry.npmjs.org/@biomejs/biome/-/biome-2.6.11.tgz) · Repository terms unresolved.
