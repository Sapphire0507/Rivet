# @uppy/dashboard · 6.0.4

Universal UI plugin for Uppy.

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view @uppy/dashboard@6.0.4 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @uppy/dashboard@6.0.4`. Check required build scripts separately. Peer constraints: `{"@uppy/core": "^6.4.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://uppy.io) · [Distribution](https://registry.npmjs.org/@uppy/dashboard/-/dashboard-6.0.4.tgz) · [Repository terms](https://raw.githubusercontent.com/transloadit/uppy/main/LICENSE)
