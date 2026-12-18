# @use-gesture/react · 10.3.1

React target for @use-gesture

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — useDrag

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @use-gesture/react@10.3.1`. Check required build scripts separately. Peer constraints: `{"react": ">= 16.8.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://use-gesture.netlify.app) · [Distribution](https://registry.npmjs.org/@use-gesture/react/-/react-10.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/pmndrs/use-gesture/main/LICENSE)
