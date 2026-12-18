# @tanstack/react-virtual · 3.15.3

Headless UI for virtualizing scrollable elements in React

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — useVirtualizer

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tanstack/react-virtual@3.15.3`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "react-dom": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://tanstack.com/virtual) · [Distribution](https://registry.npmjs.org/@tanstack/react-virtual/-/react-virtual-3.15.3.tgz) · [Repository terms](https://raw.githubusercontent.com/TanStack/virtual/main/LICENSE)
