# chart.js · 4.6.3

Simple HTML5 charts using the canvas element.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view chart.js@4.6.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact chart.js@4.6.3`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"pnpm": ">=12"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://www.chartjs.org) · [Distribution](https://registry.npmjs.org/chart.js/-/chart.js-4.6.3.tgz) · [Repository terms](https://raw.githubusercontent.com/chartjs/Chart.js/master/LICENSE.md)
