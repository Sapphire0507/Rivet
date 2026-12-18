# zod · 4.6.7

TypeScript-first schema declaration and validation library with static type inference

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — safeParse and discriminatedUnion

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact zod@4.6.7`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://zod.dev) · [Distribution](https://registry.npmjs.org/zod/-/zod-4.6.7.tgz) · [Repository terms](https://raw.githubusercontent.com/colinhacks/zod/main/LICENSE)
