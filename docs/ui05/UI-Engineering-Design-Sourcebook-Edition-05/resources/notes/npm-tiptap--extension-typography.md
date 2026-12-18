# @tiptap/extension-typography · 3.35.2

typography extension for tiptap

**Decision** — Measure fallback line wraps and load only the scripts and weights needed. Check shaping, combining marks and reserved font names.

**Entry points to inspect** — Inspect public entries with `npm view @tiptap/extension-typography@3.35.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tiptap/extension-typography@3.35.2`. Check required build scripts separately. Peer constraints: `{"@tiptap/core": "3.35.2"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — System stack. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://tiptap.dev) · [Distribution](https://registry.npmjs.org/@tiptap/extension-typography/-/extension-typography-3.35.2.tgz) · [Repository terms](https://raw.githubusercontent.com/ueberdosis/tiptap/main/LICENSE.md)
