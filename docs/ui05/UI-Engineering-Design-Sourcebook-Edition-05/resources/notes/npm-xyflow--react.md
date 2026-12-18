# @xyflow/react · 13.1.0

React Flow - A highly customizable React library for building node-based editors and interactive flow charts.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view @xyflow/react@13.1.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @xyflow/react@13.1.0`. Check required build scripts separately. Peer constraints: `{"react": ">=18", "react-dom": ">=18", "@types/react": ">=18", "@types/react-dom": ">=18"}`. Runtime constraints: `{"node": ">=20"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://reactflow.dev) · [Distribution](https://registry.npmjs.org/@xyflow/react/-/react-13.1.0.tgz) · [Repository terms](https://raw.githubusercontent.com/xyflow/xyflow/main/LICENSE)
