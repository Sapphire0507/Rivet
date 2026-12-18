# @dnd-kit/sortable · 10.0.0

Official sortable preset and sensors for dnd kit

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — SortableContext and useSortable

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @dnd-kit/sortable@10.0.0`. Check required build scripts separately. Peer constraints: `{"react": ">=16.8.0", "@dnd-kit/core": "^6.3.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/clauderic/dnd-kit#readme) · [Distribution](https://registry.npmjs.org/@dnd-kit/sortable/-/sortable-10.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/clauderic/dnd-kit/main/LICENSE)
