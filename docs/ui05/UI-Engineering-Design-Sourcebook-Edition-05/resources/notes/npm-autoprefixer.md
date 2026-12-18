# autoprefixer · 10.7.1

Parse CSS and add vendor prefixes to CSS rules using values from the Can I Use website

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view autoprefixer@10.7.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact autoprefixer@10.7.1`. Check required build scripts separately. Peer constraints: `{"postcss": "^8.1.0"}`. Runtime constraints: `{"node": "^10 || ^12 || >=14"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/postcss/autoprefixer#readme) · [Distribution](https://registry.npmjs.org/autoprefixer/-/autoprefixer-10.7.1.tgz) · [Repository terms](https://raw.githubusercontent.com/postcss/autoprefixer/main/LICENSE)
