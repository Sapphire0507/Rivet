# lottie-web · 5.13.0

After Effects plugin for exporting animations to SVG + JavaScript or canvas + JavaScript

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view lottie-web@5.13.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact lottie-web@5.13.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/airbnb/lottie-web#readme) · [Distribution](https://registry.npmjs.org/lottie-web/-/lottie-web-5.13.0.tgz) · [Repository terms](https://raw.githubusercontent.com/airbnb/lottie-web/master/LICENSE.md)
