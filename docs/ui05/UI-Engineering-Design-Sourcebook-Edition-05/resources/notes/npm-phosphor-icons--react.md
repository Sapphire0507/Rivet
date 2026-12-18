# @phosphor-icons/react · 2.1.10

A clean and friendly icon family for React

**Decision** — Reserve the aspect ratio. Keep decorative SVG out of the name computation and inspect every icon or photograph for separate rights.

**Entry points to inspect** — Inspect public entries with `npm view @phosphor-icons/react@2.1.10 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @phosphor-icons/react@2.1.10`. Check required build scripts separately. Peer constraints: `{"react": ">= 16.8", "react-dom": ">= 16.8"}`. Runtime constraints: `{"node": ">=10"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Original inline SVG. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://phosphoricons.com) · [Distribution](https://registry.npmjs.org/@phosphor-icons/react/-/react-2.1.10.tgz) · [Repository terms](https://raw.githubusercontent.com/phosphor-icons/react/master/LICENSE)
