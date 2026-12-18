# postcss · 8.5.35

Tool for transforming styles with JS plugins

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — parse and process

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact postcss@8.5.35`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": "^10 || ^12 || >=14"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://postcss.org/) · [Distribution](https://registry.npmjs.org/postcss/-/postcss-8.5.35.tgz) · [Repository terms](https://raw.githubusercontent.com/postcss/postcss/main/LICENSE)
