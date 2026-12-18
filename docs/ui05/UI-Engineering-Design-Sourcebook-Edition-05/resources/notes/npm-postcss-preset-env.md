# postcss-preset-env · 11.6.3

Convert modern CSS into something browsers understand

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view postcss-preset-env@11.6.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"postcss": "^8.4"}`. Runtime constraints: `{"node": ">=20.19.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT-0. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/csstools/postcss-plugins/tree/main/plugin-packs/postcss-preset-env#readme) · [Distribution](https://registry.npmjs.org/postcss-preset-env/-/postcss-preset-env-11.6.3.tgz) · [Repository terms](https://raw.githubusercontent.com/csstools/postcss-plugins/main/LICENSE.md)
