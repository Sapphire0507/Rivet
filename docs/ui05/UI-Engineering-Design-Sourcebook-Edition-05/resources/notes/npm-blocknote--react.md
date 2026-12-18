# @blocknote/react · 0.58.0

A "Notion-style" block-based extensible text editor built on top of Prosemirror and Tiptap.

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view @blocknote/react@0.58.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"react": "^18.0 || ^19.0 || >= 19.0.0-rc", "react-dom": "^18.0 || ^19.0 || >= 19.0.0-rc"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MPL-2.0. Package marker MPL family. Repository marker MPL family. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/TypeCellOS/BlockNote) · [Distribution](https://registry.npmjs.org/@blocknote/react/-/react-0.58.0.tgz) · [Repository terms](https://raw.githubusercontent.com/TypeCellOS/BlockNote/main/LICENSE.txt)
