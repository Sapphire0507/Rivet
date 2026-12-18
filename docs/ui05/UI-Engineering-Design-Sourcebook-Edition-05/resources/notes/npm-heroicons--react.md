# @heroicons/react · 2.2.0

React SVG icons in multiple stroke and fill treatments.

**Decision** — Reserve the aspect ratio. Keep decorative SVG out of the name computation and inspect every icon or photograph for separate rights.

**Entry points to inspect** — Inspect public entries with `npm view @heroicons/react@2.2.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @heroicons/react@2.2.0`. Check required build scripts separately. Peer constraints: `{"react": ">= 16 || ^19.0.0-rc"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Original inline SVG. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/tailwindlabs/heroicons#readme) · [Distribution](https://registry.npmjs.org/@heroicons/react/-/react-2.2.0.tgz) · [Repository terms](https://raw.githubusercontent.com/tailwindlabs/heroicons/master/LICENSE)
