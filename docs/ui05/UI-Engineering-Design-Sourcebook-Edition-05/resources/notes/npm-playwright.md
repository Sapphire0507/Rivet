# playwright · 1.66.0

A high-level API to automate web browsers

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view playwright@1.66.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact playwright@1.66.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/microsoft/playwright) · [Distribution](https://registry.npmjs.org/playwright/-/playwright-1.66.0.tgz) · [Repository terms](https://raw.githubusercontent.com/microsoft/playwright/main/LICENSE)
