# react-intersection-observer · 11.0.1

Monitor if a component is inside the viewport, using IntersectionObserver API

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view react-intersection-observer@11.0.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-intersection-observer@11.0.1`. Check required build scripts separately. Peer constraints: `{"react": "^17.0.0 || ^18.0.0 || ^19.0.0", "react-dom": "^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/thebuilder/react-intersection-observer#readme) · [Distribution](https://registry.npmjs.org/react-intersection-observer/-/react-intersection-observer-11.0.1.tgz) · [Repository terms](https://raw.githubusercontent.com/thebuilder/react-intersection-observer/main/LICENSE)
