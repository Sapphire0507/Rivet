# style-dictionary · 5.8.1

Style once, use everywhere. A build system for creating cross-platform styles.

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — Inspect public entries with `npm view style-dictionary@5.8.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=22.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Apache-2.0. Package marker unresolved. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://styledictionary.com) · [Distribution](https://registry.npmjs.org/style-dictionary/-/style-dictionary-5.8.1.tgz) · Repository terms unresolved.
