# animejs · 5.1.0

Fast, versatile and lightweight animation engine for the web

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view animejs@5.1.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact animejs@5.1.0`. Check required build scripts separately. Peer constraints: `{"three": ">=0.150.0", "@types/three": ">=0.150.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://animejs.com) · [Distribution](https://registry.npmjs.org/animejs/-/animejs-5.1.0.tgz) · [Repository terms](https://raw.githubusercontent.com/juliangarnier/anime/master/LICENSE.md)
