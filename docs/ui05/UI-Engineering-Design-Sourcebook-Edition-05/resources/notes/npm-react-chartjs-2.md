# react-chartjs-2 · 6.0.0

React components for Chart.js.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view react-chartjs-2@6.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-chartjs-2@6.0.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "chart.js": "^4.1.1"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react-chartjs-2.js.org) · [Distribution](https://registry.npmjs.org/react-chartjs-2/-/react-chartjs-2-6.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/reactchartjs/react-chartjs-2/master/LICENSE)
