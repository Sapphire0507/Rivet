# webdriverio · 10.2.0

Next-gen browser and mobile automation test framework for Node.js

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view webdriverio@10.2.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact webdriverio@10.2.0`. Check required build scripts separately. Peer constraints: `{"puppeteer-core": ">=24 <26"}`. Runtime constraints: `{"node": ">=22.23.4 <23 || >=24.22.1 <25 || >=26.12.1"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://webdriver.io) · [Distribution](https://registry.npmjs.org/webdriverio/-/webdriverio-10.2.0.tgz) · [Repository terms](https://raw.githubusercontent.com/webdriverio/webdriverio/main/LICENSE)
