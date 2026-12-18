# svgo · 4.1.0

SVGO is a Node.js library and command-line application for optimizing vector images.

**Decision** — Reserve the aspect ratio. Keep decorative SVG out of the name computation and inspect every icon or photograph for separate rights.

**Entry points to inspect** — Inspect public entries with `npm view svgo@4.1.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact svgo@4.1.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=16"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Original inline SVG. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://svgo.dev) · [Distribution](https://registry.npmjs.org/svgo/-/svgo-4.1.0.tgz) · [Repository terms](https://raw.githubusercontent.com/svg/svgo/main/LICENSE)
