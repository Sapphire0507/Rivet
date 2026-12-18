# @glideapps/glide-data-grid · 6.0.3

React data grid for beautifully displaying and editing large amounts of data with amazing performance.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view @glideapps/glide-data-grid@6.0.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @glideapps/glide-data-grid@6.0.3`. Check required build scripts separately. Peer constraints: `{"react": "^16.12.0 || 17.x || 18.x", "lodash": "^4.17.19", "marked": "^4.0.10", "react-dom": "^16.12.0 || 17.x || 18.x", "react-responsive-carousel": "^3.2.7"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://grid.glideapps.com) · [Distribution](https://registry.npmjs.org/@glideapps/glide-data-grid/-/glide-data-grid-6.0.3.tgz) · [Repository terms](https://raw.githubusercontent.com/glideapps/glide-data-grid/main/LICENSE)
