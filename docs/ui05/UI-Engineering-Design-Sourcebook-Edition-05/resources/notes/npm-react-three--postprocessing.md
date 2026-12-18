# @react-three/postprocessing · 3.2.2

postprocessing wrapper for React and @react-three/fiber

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view @react-three/postprocessing@3.2.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @react-three/postprocessing@3.2.2`. Check required build scripts separately. Peer constraints: `{"react": "^19.0.0", "three": ">= 0.156.0", "postprocessing": "^6.36.0", "@react-three/fiber": ">=9.7.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/react-postprocessing#readme) · [Distribution](https://registry.npmjs.org/@react-three/postprocessing/-/postprocessing-3.2.2.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/react-postprocessing/master/LICENSE)
