# @react-three/drei · 10.7.9

useful add-ons for react-three-fiber

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — OrbitControls and useGLTF

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @react-three/drei@10.7.9`. Check required build scripts separately. Peer constraints: `{"react": "^19", "three": ">=0.159", "react-dom": "^19", "@react-three/fiber": "^9.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/drei) · [Distribution](https://registry.npmjs.org/@react-three/drei/-/drei-10.7.9.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/drei/master/LICENSE)
