# @tanstack/react-table · 9.3.1

Headless UI for building powerful tables & datagrids for React.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — useReactTable and getCoreRowModel

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tanstack/react-table@9.3.1`. Check required build scripts separately. Peer constraints: `{"react": ">=18"}`. Runtime constraints: `{"node": ">=20"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://tanstack.com/table) · [Distribution](https://registry.npmjs.org/@tanstack/react-table/-/react-table-9.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/TanStack/table/main/LICENSE)
