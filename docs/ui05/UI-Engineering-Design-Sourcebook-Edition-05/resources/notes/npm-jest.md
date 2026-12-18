# jest · 30.5.2

Delightful JavaScript Testing.

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view jest@30.5.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact jest@30.5.2`. Check required build scripts separately. Peer constraints: `{"node-notifier": "^8.0.1 || ^9.0.0 || ^10.0.0"}`. Runtime constraints: `{"node": "^18.14.0 || ^20.0.0 || ^22.0.0 || >=24.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://jestjs.io/) · [Distribution](https://registry.npmjs.org/jest/-/jest-30.5.2.tgz) · [Repository terms](https://raw.githubusercontent.com/jestjs/jest/main/LICENSE)
