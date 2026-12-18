# file-saver · 2.0.5

An HTML5 saveAs() FileSaver implementation

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view file-saver@2.0.5 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact file-saver@2.0.5`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/eligrey/FileSaver.js#readme) · [Distribution](https://registry.npmjs.org/file-saver/-/file-saver-2.0.5.tgz) · [Repository terms](https://raw.githubusercontent.com/eligrey/FileSaver.js/master/LICENSE.md)
