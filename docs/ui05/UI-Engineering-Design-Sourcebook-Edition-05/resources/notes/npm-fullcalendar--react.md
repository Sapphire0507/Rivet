# @fullcalendar/react · 7.2.0

FullCalendar React package for rendering a calendar

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — FullCalendar, events and initialView

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @fullcalendar/react@7.2.0`. Check required build scripts separately. Peer constraints: `{"react": "^17 || ^18 || ^19", "react-dom": "^17 || ^18 || ^19", "temporal-polyfill": "^1.0.7"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://fullcalendar.io) · [Distribution](https://registry.npmjs.org/@fullcalendar/react/-/react-7.2.0.tgz) · [Repository terms](https://raw.githubusercontent.com/fullcalendar/fullcalendar/main/LICENSE.md)
