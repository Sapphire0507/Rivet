# vitest · 5.1.2

Next generation testing framework powered by Vite

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — describe, it and expect

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact vitest@5.1.2`. Check required build scripts separately. Peer constraints: `{"vite": "^6.4.0 || ^7.0.0 || ^8.0.0", "jsdom": "*", "happy-dom": "*", "@vitest/ui": "5.1.2", "@types/node": "^22.0.0 || >=24.0.0", "@edge-runtime/vm": "*", "@opentelemetry/api": "^1.9.0", "@vitest/coverage-v8": "5.1.2", "@vitest/browser-preview": "5.1.2", "@vitest/coverage-istanbul": "5.1.2", "@vitest/browser-playwright": "5.1.2", "@vitest/browser-webdriverio": "^5.0.0-beta.5 || >=5.0.0"}`. Runtime constraints: `{"node": "^22.12.0 || ^24.0.0 || >=26.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://vitest.dev) · [Distribution](https://registry.npmjs.org/vitest/-/vitest-5.1.2.tgz) · [Repository terms](https://raw.githubusercontent.com/vitest-dev/vitest/main/LICENSE)
