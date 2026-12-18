# react-dropzone · 20.2.3

Simple HTML5 drag-drop zone with React.js

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — useDropzone and getRootProps

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-dropzone@20.2.3`. Check required build scripts separately. Peer constraints: `{"react": ">= 18", "@types/react": "*"}`. Runtime constraints: `{"node": ">= 22"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/react-dropzone/react-dropzone) · [Distribution](https://registry.npmjs.org/react-dropzone/-/react-dropzone-20.2.3.tgz) · [Repository terms](https://raw.githubusercontent.com/react-dropzone/react-dropzone/master/LICENSE)
