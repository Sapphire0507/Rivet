# tailwind-merge · 3.7.3

Merge Tailwind CSS classes without style conflicts

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — twMerge conflict resolution

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact tailwind-merge@3.7.3`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/dcastil/tailwind-merge) · [Distribution](https://registry.npmjs.org/tailwind-merge/-/tailwind-merge-3.7.3.tgz) · [Repository terms](https://raw.githubusercontent.com/dcastil/tailwind-merge/main/LICENSE.md)
