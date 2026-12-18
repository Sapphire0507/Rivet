# aria-query · 5.3.2

Programmatic access to the ARIA specification

**Decision** — Check computed role, name and focus order in context. Compare automated output with a complete keyboard journey.

**Entry points to inspect** — Inspect public entries with `npm view aria-query@5.3.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact aria-query@5.3.2`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 0.4"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native controls and manual inspection. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/A11yance/aria-query#readme) · [Distribution](https://registry.npmjs.org/aria-query/-/aria-query-5.3.2.tgz) · [Repository terms](https://raw.githubusercontent.com/A11yance/aria-query/main/LICENSE)
