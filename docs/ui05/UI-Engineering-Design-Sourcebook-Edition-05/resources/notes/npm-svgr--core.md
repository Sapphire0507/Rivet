# @svgr/core · 8.1.0

Transform SVG into React Components.

**Decision** — Reserve the aspect ratio. Keep decorative SVG out of the name computation and inspect every icon or photograph for separate rights.

**Entry points to inspect** — Inspect public entries with `npm view @svgr/core@8.1.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @svgr/core@8.1.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=14"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Original inline SVG. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react-svgr.com) · [Distribution](https://registry.npmjs.org/@svgr/core/-/core-8.1.0.tgz) · [Repository terms](https://raw.githubusercontent.com/gregberge/svgr/main/LICENSE)
