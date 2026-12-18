# @react-three/fiber · 9.8.2

A React renderer for Threejs

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Canvas, useFrame and useThree

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"expo": ">=43.0", "react": ">=19 <19.4", "three": ">=0.156", "expo-gl": ">=11.0", "react-dom": ">=19 <19.4", "expo-asset": ">=8.4", "react-native": ">=0.78", "expo-file-system": ">=11.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/react-three-fiber#readme) · [Distribution](https://registry.npmjs.org/@react-three/fiber/-/fiber-9.8.2.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/react-three-fiber/master/LICENSE)
