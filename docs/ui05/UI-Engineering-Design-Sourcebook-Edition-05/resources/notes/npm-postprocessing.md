# postprocessing · 6.39.6

A post processing library for three.js.

**Decision** — Cap pixel ratio and allocate buffers once. Pause offscreen, dispose textures and handle context loss. Keep the poster available.

**Entry points to inspect** — Inspect public entries with `npm view postprocessing@6.39.6 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"three": ">= 0.168.0 < 0.188.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — SVG viewBox or a static poster. See the [local interaction specimen](../../patterns/demo.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Zlib. Package marker unresolved. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/postprocessing) · [Distribution](https://registry.npmjs.org/postprocessing/-/postprocessing-6.39.6.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/postprocessing/main/LICENSE.md)
