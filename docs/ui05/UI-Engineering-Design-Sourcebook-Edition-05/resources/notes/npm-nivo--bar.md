# @nivo/bar · 0.99.0

Bar chart layouts and renderers for React.

**Decision** — Normalize missing points before rendering. Preserve row IDs across sorting and expose a text equivalent for visual encodings.

**Entry points to inspect** — Inspect public entries with `npm view @nivo/bar@0.99.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @nivo/bar@0.99.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.14 || ^17.0 || ^18.0 || ^19.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — HTML table or meter. See the [local interaction specimen](../../patterns/table.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/plouc/nivo) · [Distribution](https://registry.npmjs.org/@nivo/bar/-/bar-0.99.0.tgz) · [Repository terms](https://raw.githubusercontent.com/plouc/nivo/master/LICENSE.md)
