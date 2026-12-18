# @react-three/a11y · 3.0.0

👩‍🦯 Provide accessibility support to R3F such as focus indication, keyboard tab index, and screen reader support

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view @react-three/a11y@3.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @react-three/a11y@3.0.0`. Check required build scripts separately. Peer constraints: `{"react": ">=18.0", "three": ">=0.133.0", "react-dom": ">=18.0", "@react-three/fiber": ">=8.0"}`. Runtime constraints: `{"node": ">=10"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/react-three-a11y#readme) · [Distribution](https://registry.npmjs.org/@react-three/a11y/-/a11y-3.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/react-three-a11y/main/LICENSE)
