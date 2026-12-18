# aos · 2.3.4

Animate on scroll library

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view aos@2.3.4 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact aos@2.3.4`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://michalsnik.github.io/aos/) · [Distribution](https://registry.npmjs.org/aos/-/aos-2.3.4.tgz) · [Repository terms](https://raw.githubusercontent.com/michalsnik/aos/next/LICENSE)
