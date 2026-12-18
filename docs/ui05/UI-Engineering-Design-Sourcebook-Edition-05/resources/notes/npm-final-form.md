# final-form · 5.0.1

🏁 Framework agnostic, high performance, subscription-based form state management

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view final-form@5.0.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact final-form@5.0.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=18"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/final-form/final-form#readme) · [Distribution](https://registry.npmjs.org/final-form/-/final-form-5.0.1.tgz) · [Repository terms](https://raw.githubusercontent.com/final-form/final-form/main/LICENSE)
