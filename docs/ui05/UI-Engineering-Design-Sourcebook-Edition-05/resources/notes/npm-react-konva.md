# react-konva · 19.3.2

React components for the Konva 2d canvas library. Build interactive graphics, design editors, and whiteboards with JSX.

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view react-konva@19.3.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-konva@19.3.2`. Check required build scripts separately. Peer constraints: `{"konva": "^8.0.1 || ^7.2.5 || ^9.0.0 || ^10.0.0", "react": "^19.3.0", "react-dom": "^19.3.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://konvajs.org/docs/react/index.html) · [Distribution](https://registry.npmjs.org/react-konva/-/react-konva-19.3.2.tgz) · [Repository terms](https://raw.githubusercontent.com/konvajs/react-konva/master/LICENSE)
