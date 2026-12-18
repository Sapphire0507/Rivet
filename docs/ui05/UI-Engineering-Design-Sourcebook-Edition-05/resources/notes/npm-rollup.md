# rollup · 5.0.2

Next-generation ES module bundler

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — Inspect public entries with `npm view rollup@5.0.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact rollup@5.0.2`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"npm": ">=10.9.3", "node": ">=22.22.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://rollupjs.org/) · [Distribution](https://registry.npmjs.org/rollup/-/rollup-5.0.2.tgz) · [Repository terms](https://raw.githubusercontent.com/rollup/rollup/master/LICENSE.md)
