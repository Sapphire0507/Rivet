# lexical · 0.54.0

Lexical is an extensible text editor framework that provides excellent reliability, accessible and performance.

**Decision** — Keep canonical data separate from the DOM. Verify paste sanitization, IME composition, undo history and output encoding.

**Entry points to inspect** — createEditor and editor.update

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact lexical@0.54.0`. Check required build scripts separately. Peer constraints: `{"typescript": ">=5.2"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Textarea with plain text preview. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/meta/lexical) · [Distribution](https://registry.npmjs.org/lexical/-/lexical-0.54.0.tgz) · [Repository terms](https://raw.githubusercontent.com/meta/lexical/main/LICENSE)
