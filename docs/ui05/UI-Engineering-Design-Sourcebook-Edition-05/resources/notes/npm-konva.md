# konva · 10.14.0

HTML5 2d canvas library for interactive graphics, design editors, whiteboards, and diagrams.

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view konva@10.14.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact konva@10.14.0`. Check required build scripts separately. Peer constraints: `{"canvas": "^3.0.0", "skia-canvas": "^3.0.0 || ^4.0.0", "@napi-rs/canvas": "^1.1.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://konvajs.org/) · [Distribution](https://registry.npmjs.org/konva/-/konva-10.14.0.tgz) · [Repository terms](https://raw.githubusercontent.com/konvajs/konva/master/LICENSE)
