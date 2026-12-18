# cssnano · 10.1.1

A modular CSS minifier, built on top of the PostCSS ecosystem.

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view cssnano@10.1.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"postcss": "^8.5.34"}`. Runtime constraints: `{"node": "^22.22.3 || ^24.15.0 || >=26.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/cssnano/cssnano) · [Distribution](https://registry.npmjs.org/cssnano/-/cssnano-10.1.1.tgz) · Repository terms unresolved.
