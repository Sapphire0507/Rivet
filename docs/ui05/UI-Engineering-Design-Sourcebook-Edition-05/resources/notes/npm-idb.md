# idb · 8.0.4

A small wrapper that makes IndexedDB usable

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — openDB and transaction

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact idb@8.0.4`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares ISC. Package marker ISC. Repository marker ISC. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/jakearchibald/idb) · [Distribution](https://registry.npmjs.org/idb/-/idb-8.0.4.tgz) · [Repository terms](https://raw.githubusercontent.com/jakearchibald/idb/main/LICENSE)
