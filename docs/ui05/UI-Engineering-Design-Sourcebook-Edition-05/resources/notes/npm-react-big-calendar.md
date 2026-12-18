# react-big-calendar · 1.20.0

Calendar! with events

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view react-big-calendar@1.20.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-big-calendar@1.20.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.14.0 || ^17 || ^18 || ^19", "react-dom": "^16.14.0 || ^17 || ^18 || ^19"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/bigcalendar/react-big-calendar#readme) · [Distribution](https://registry.npmjs.org/react-big-calendar/-/react-big-calendar-1.20.0.tgz) · [Repository terms](https://raw.githubusercontent.com/bigcalendar/react-big-calendar/master/LICENSE)
