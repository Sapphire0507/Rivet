# @testing-library/user-event · 14.6.15

Fire events the same way the user does

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view @testing-library/user-event@14.6.15 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @testing-library/user-event@14.6.15`. Check required build scripts separately. Peer constraints: `{"@testing-library/dom": ">=7.21.4"}`. Runtime constraints: `{"npm": ">=6", "node": ">=12"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/testing-library/user-event#readme) · [Distribution](https://registry.npmjs.org/@testing-library/user-event/-/user-event-14.6.15.tgz) · [Repository terms](https://raw.githubusercontent.com/testing-library/user-event/main/LICENSE)
