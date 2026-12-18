# @uppy/core · 6.4.0

File selection, upload queue and plugin lifecycle management.

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Uppy, addFile and upload

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @uppy/core@6.4.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://uppy.io) · [Distribution](https://registry.npmjs.org/@uppy/core/-/core-6.4.0.tgz) · [Repository terms](https://raw.githubusercontent.com/transloadit/uppy/main/LICENSE)
