# @fullcalendar/daygrid · 6.1.22

FullCalendar v6 only (in v7, this plugin is built into each framework package, e.g. @fullcalendar/react/daygrid). Display events on a month view or "day grid" view

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view @fullcalendar/daygrid@6.1.22 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @fullcalendar/daygrid@6.1.22`. Check required build scripts separately. Peer constraints: `{"@fullcalendar/core": "~6.1.22"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://fullcalendar.io/docs/month-view) · [Distribution](https://registry.npmjs.org/@fullcalendar/daygrid/-/daygrid-6.1.22.tgz) · [Repository terms](https://raw.githubusercontent.com/fullcalendar/fullcalendar/main/LICENSE.md)
