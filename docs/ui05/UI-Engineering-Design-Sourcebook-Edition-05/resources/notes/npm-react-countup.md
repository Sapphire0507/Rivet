# react-countup · 6.5.3

A React component wrapper around CountUp.js

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Inspect public entries with `npm view react-countup@6.5.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-countup@6.5.3`. Check required build scripts separately. Peer constraints: `{"react": ">= 16.3.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react-countup.now.sh/) · [Distribution](https://registry.npmjs.org/react-countup/-/react-countup-6.5.3.tgz) · [Repository terms](https://raw.githubusercontent.com/glennreyes/react-countup/master/LICENSE)
