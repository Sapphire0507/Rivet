# lightningcss · 1.33.0

A CSS parser, transformer, and minifier written in Rust

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view lightningcss@1.33.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 12.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MPL-2.0. Package marker MPL family. Repository marker MPL family. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/parcel-bundler/lightningcss#readme) · [Distribution](https://registry.npmjs.org/lightningcss/-/lightningcss-1.33.0.tgz) · [Repository terms](https://raw.githubusercontent.com/parcel-bundler/lightningcss/master/LICENSE)
