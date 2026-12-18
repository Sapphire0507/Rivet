# lottie-react · 3.1.2

Lottie animations in React: one component for the easy path, the whole engine when you need control.

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view lottie-react@3.1.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact lottie-react@3.1.2`. Check required build scripts separately. Peer constraints: `{"react": "^18.2.0 || ^19.0.0", "react-dom": "^18.2.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://lottiereact.com) · [Distribution](https://registry.npmjs.org/lottie-react/-/lottie-react-3.1.2.tgz) · [Repository terms](https://raw.githubusercontent.com/Gamote/lottie-react/main/LICENSE.md)
