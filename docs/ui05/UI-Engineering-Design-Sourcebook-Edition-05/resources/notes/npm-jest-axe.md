# jest-axe · 11.0.0

Custom Jest matcher for aXe for testing accessibility

**Decision** — Check computed role, name and focus order in context. Compare automated output with a complete keyboard journey.

**Entry points to inspect** — Inspect public entries with `npm view jest-axe@11.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact jest-axe@11.0.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 18.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native controls and manual inspection. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/NickColley/jest-axe#readme) · [Distribution](https://registry.npmjs.org/jest-axe/-/jest-axe-11.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/NickColley/jest-axe/main/LICENSE.txt)
