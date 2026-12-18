# @testing-library/jest-dom · 8.0.0

Custom jest matchers to test the state of the DOM

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view @testing-library/jest-dom@8.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @testing-library/jest-dom@8.0.0`. Check required build scripts separately. Peer constraints: `{"vitest": ">=5 <6", "@testing-library/dom": ">=10 <11"}`. Runtime constraints: `{"npm": ">=6", "node": ">=22", "yarn": ">=1"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/testing-library/jest-dom#readme) · [Distribution](https://registry.npmjs.org/@testing-library/jest-dom/-/jest-dom-8.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/testing-library/jest-dom/main/LICENSE)
