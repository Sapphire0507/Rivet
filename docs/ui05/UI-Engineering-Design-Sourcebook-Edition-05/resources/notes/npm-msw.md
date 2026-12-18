# msw · 3.0.11

The industry standard for API mocking in JavaScript.

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — http and HttpResponse

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact msw@3.0.11`. Check required build scripts separately. Peer constraints: `{"vite": ">=6", "graphql": ">=16", "typescript": ">=5.9.x"}`. Runtime constraints: `{"node": ">=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://mswjs.io) · [Distribution](https://registry.npmjs.org/msw/-/msw-3.0.11.tgz) · [Repository terms](https://raw.githubusercontent.com/mswjs/msw/main/LICENSE.md)
