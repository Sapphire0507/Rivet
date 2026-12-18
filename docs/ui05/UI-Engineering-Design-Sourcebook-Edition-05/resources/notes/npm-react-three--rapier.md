# @react-three/rapier · 2.2.0

Rigid-body physics bindings for React Three Fiber.

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view @react-three/rapier@2.2.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"react": "^19", "three": ">=0.159.0", "@react-three/fiber": "^9.0.4"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares None. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/react-three-rapier/tree/master#readme) · [Distribution](https://registry.npmjs.org/@react-three/rapier/-/rapier-2.2.0.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/react-three-rapier/main/LICENSE)
