# mermaid · 13.0.0

Markdown-ish syntax for generating flowcharts and other diagrams.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view mermaid@13.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact mermaid@13.0.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/mermaid-js/mermaid) · [Distribution](https://registry.npmjs.org/mermaid/-/mermaid-13.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/mermaid-js/mermaid/develop/LICENSE)
