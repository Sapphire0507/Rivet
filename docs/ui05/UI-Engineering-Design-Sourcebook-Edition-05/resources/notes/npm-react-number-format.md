# react-number-format · 5.4.5

React component to format number in an input or as a text.

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view react-number-format@5.4.5 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-number-format@5.4.5`. Check required build scripts separately. Peer constraints: `{"react": "^0.14 || ^15.0.0 || ^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0", "react-dom": "^0.14 || ^15.0.0 || ^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://s-yadav.github.io/react-number-format/docs/intro) · [Distribution](https://registry.npmjs.org/react-number-format/-/react-number-format-5.4.5.tgz) · [Repository terms](https://raw.githubusercontent.com/s-yadav/react-number-format/master/LICENSE)
