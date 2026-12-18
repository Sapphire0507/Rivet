# @number-flow/react · 0.6.2

A component to transition and format numbers.

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view @number-flow/react@0.6.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @number-flow/react@0.6.2`. Check required build scripts separately. Peer constraints: `{"react": "^18 || ^19", "react-dom": "^18 || ^19"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://number-flow.barvian.me) · [Distribution](https://registry.npmjs.org/@number-flow/react/-/react-0.6.2.tgz) · [Repository terms](https://raw.githubusercontent.com/barvian/number-flow/main/LICENSE.md)
