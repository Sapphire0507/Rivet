# react-hook-form · 7.93.0

Performant, flexible and extensible forms library for React Hooks

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — useForm, register and handleSubmit

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-hook-form@7.93.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.8.0 || ^17 || ^18 || ^19", "@types/react": "*"}`. Runtime constraints: `{"node": ">=18.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react-hook-form.com) · [Distribution](https://registry.npmjs.org/react-hook-form/-/react-hook-form-7.93.0.tgz) · [Repository terms](https://raw.githubusercontent.com/react-hook-form/react-hook-form/master/LICENSE)
