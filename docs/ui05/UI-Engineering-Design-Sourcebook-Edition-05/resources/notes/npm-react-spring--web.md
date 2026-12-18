# @react-spring/web · 10.1.2

`react-dom` support

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — animated and useSpring

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @react-spring/web@10.1.2`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "react-dom": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pmndrs/react-spring#readme) · [Distribution](https://registry.npmjs.org/@react-spring/web/-/web-10.1.2.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/react-spring/next/LICENSE)
