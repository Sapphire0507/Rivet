# paper · 0.17.0

The Swiss Army Knife of Vector Graphics Scripting

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view paper@0.17.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact paper@0.17.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=8.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/paperjs/paper.js) · [Distribution](https://registry.npmjs.org/paper/-/paper-0.17.0.tgz) · [Repository terms](https://raw.githubusercontent.com/paperjs/paper.js/main/LICENSE.txt)
