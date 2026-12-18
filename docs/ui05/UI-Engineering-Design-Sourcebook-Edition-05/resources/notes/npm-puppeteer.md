# puppeteer · 26.3.0

A high-level API to control headless Chrome over the DevTools Protocol

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view puppeteer@26.3.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Apache-2.0. Package marker unresolved. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/puppeteer/puppeteer/tree/main#readme) · [Distribution](https://registry.npmjs.org/puppeteer/-/puppeteer-26.3.0.tgz) · [Repository terms](https://raw.githubusercontent.com/puppeteer/puppeteer/main/LICENSE)
