# valibot · 1.6.0

The modular and type safe schema library for validating structural data

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view valibot@1.6.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact valibot@1.6.0`. Check required build scripts separately. Peer constraints: `{"typescript": ">=5"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://valibot.dev) · [Distribution](https://registry.npmjs.org/valibot/-/valibot-1.6.0.tgz) · [Repository terms](https://raw.githubusercontent.com/open-circle/valibot/main/LICENSE.md)
