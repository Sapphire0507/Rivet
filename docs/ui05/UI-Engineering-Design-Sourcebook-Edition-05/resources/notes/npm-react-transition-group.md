# react-transition-group · 4.4.5

A react component toolset for managing animations

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view react-transition-group@4.4.5 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"react": ">=16.6.0", "react-dom": ">=16.6.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares BSD-3-Clause. Package marker BSD family. Repository marker BSD family. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/reactjs/react-transition-group#readme) · [Distribution](https://registry.npmjs.org/react-transition-group/-/react-transition-group-4.4.5.tgz) · [Repository terms](https://raw.githubusercontent.com/reactjs/react-transition-group/master/LICENSE)
