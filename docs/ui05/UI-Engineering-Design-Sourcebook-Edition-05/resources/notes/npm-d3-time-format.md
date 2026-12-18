# d3-time-format · 4.1.1

A JavaScript time formatter and parser inspired by strftime and strptime.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view d3-time-format@4.1.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact d3-time-format@4.1.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=12"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares ISC. Package marker ISC. Repository marker ISC. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://d3js.org/d3-time-format/) · [Distribution](https://registry.npmjs.org/d3-time-format/-/d3-time-format-4.1.1.tgz) · [Repository terms](https://raw.githubusercontent.com/d3/d3-time-format/main/LICENSE)
