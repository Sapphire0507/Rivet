# normalize.css · 8.0.1

A modern alternative to CSS resets

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view normalize.css@8.0.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact normalize.css@8.0.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://necolas.github.io/normalize.css) · [Distribution](https://registry.npmjs.org/normalize.css/-/normalize.css-8.0.1.tgz) · [Repository terms](https://raw.githubusercontent.com/necolas/normalize.css/master/LICENSE.md)
