# jsdom · 31.3.0

A JavaScript implementation of many web standards

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view jsdom@31.3.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact jsdom@31.3.0`. Check required build scripts separately. Peer constraints: `{"@napi-rs/canvas": "^1.0.13"}`. Runtime constraints: `{"node": "^22.22.2 || ^24.15.0 || >=26.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/jsdom/jsdom#readme) · [Distribution](https://registry.npmjs.org/jsdom/-/jsdom-31.3.0.tgz) · [Repository terms](https://raw.githubusercontent.com/jsdom/jsdom/main/LICENSE.txt)
