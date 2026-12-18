# @tiptap/react · 3.35.2

React components for tiptap

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Inspect public entries with `npm view @tiptap/react@3.35.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tiptap/react@3.35.2`. Check required build scripts separately. Peer constraints: `{"react": "^17.0.0 || ^18.0.0 || ^19.0.0", "react-dom": "^17.0.0 || ^18.0.0 || ^19.0.0", "@tiptap/pm": "3.35.2", "@tiptap/core": "3.35.2", "@types/react": "^17.0.0 || ^18.0.0 || ^19.0.0", "@types/react-dom": "^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://tiptap.dev) · [Distribution](https://registry.npmjs.org/@tiptap/react/-/react-3.35.2.tgz) · [Repository terms](https://raw.githubusercontent.com/ueberdosis/tiptap/main/LICENSE.md)
