# backstopjs · 6.3.25

BackstopJS: Catch CSS curveballs.

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view backstopjs@6.3.25 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact backstopjs@6.3.25`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"npm": ">=8.0.0", "node": ">=16.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/garris/BackstopJS#readme) · [Distribution](https://registry.npmjs.org/backstopjs/-/backstopjs-6.3.25.tgz) · [Repository terms](https://raw.githubusercontent.com/garris/backstopjs/master/LICENSE)
