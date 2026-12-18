# recharts · 3.11.3

React charts

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — ResponsiveContainer, LineChart and XAxis

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact recharts@3.11.3`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "react-is": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "react-dom": "^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "@types/react": "*"}`. Runtime constraints: `{"node": ">=18"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/recharts/recharts) · [Distribution](https://registry.npmjs.org/recharts/-/recharts-3.11.3.tgz) · [Repository terms](https://raw.githubusercontent.com/recharts/recharts/main/LICENSE)
