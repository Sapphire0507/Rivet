# react-markdown · 10.1.0

React component to render markdown

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — Markdown and components

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-markdown@10.1.0`. Check required build scripts separately. Peer constraints: `{"react": ">=18", "@types/react": ">=18"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/remarkjs/react-markdown#readme) · [Distribution](https://registry.npmjs.org/react-markdown/-/react-markdown-10.1.0.tgz) · [Repository terms](https://raw.githubusercontent.com/remarkjs/react-markdown/main/license)
