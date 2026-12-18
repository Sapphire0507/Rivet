# @google/model-viewer · 4.4.0

Easily display interactive 3D models on the web and in AR!

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view @google/model-viewer@4.4.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @google/model-viewer@4.4.0`. Check required build scripts separately. Peer constraints: `{"three": "^0.183.0"}`. Runtime constraints: `{"node": ">=6.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/google/model-viewer#readme) · [Distribution](https://registry.npmjs.org/@google/model-viewer/-/model-viewer-4.4.0.tgz) · [Repository terms](https://raw.githubusercontent.com/google/model-viewer/master/LICENSE)
