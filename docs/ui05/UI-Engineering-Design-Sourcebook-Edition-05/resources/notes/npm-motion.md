# motion · 15.0.3

An animation library for JavaScript and React.

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — motion, AnimatePresence and useReducedMotion from motion/react

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact motion@15.0.3`. Check required build scripts separately. Peer constraints: `{"react": "^18.0.0 || ^19.0.0", "remix": "^3.1.0", "react-dom": "^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/motiondivision/motion#readme) · [Distribution](https://registry.npmjs.org/motion/-/motion-15.0.3.tgz) · [Repository terms](https://raw.githubusercontent.com/motiondivision/motion/main/LICENSE.md)
