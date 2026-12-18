# react-day-picker · 10.0.3

Customizable Date Picker for React

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view react-day-picker@10.0.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-day-picker@10.0.3`. Check required build scripts separately. Peer constraints: `{"react": ">=16.8.0", "@types/react": ">=16.8.0"}`. Runtime constraints: `{"node": ">=18"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://daypicker.dev) · [Distribution](https://registry.npmjs.org/react-day-picker/-/react-day-picker-10.0.3.tgz) · [Repository terms](https://raw.githubusercontent.com/gpbl/react-day-picker/main/LICENSE)
