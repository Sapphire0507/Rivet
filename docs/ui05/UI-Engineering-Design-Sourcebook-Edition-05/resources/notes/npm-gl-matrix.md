# gl-matrix · 3.4.4

Javascript Matrix and Vector library for High Performance WebGL apps

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view gl-matrix@3.4.4 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact gl-matrix@3.4.4`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/toji/gl-matrix) · [Distribution](https://registry.npmjs.org/gl-matrix/-/gl-matrix-3.4.4.tgz) · [Repository terms](https://raw.githubusercontent.com/toji/gl-matrix/master/LICENSE.md)
