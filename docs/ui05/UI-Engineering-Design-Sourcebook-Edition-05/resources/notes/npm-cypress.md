# cypress · 16.6.0

Cypress is a next generation front end testing tool built for the modern web

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view cypress@16.6.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": "^22.0.0 || ^24.0.0 || >=26.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/cypress-io/cypress) · [Distribution](https://registry.npmjs.org/cypress/-/cypress-16.6.0.tgz) · [Repository terms](https://raw.githubusercontent.com/cypress-io/cypress/develop/LICENSE)
