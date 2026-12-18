# @reduxjs/toolkit · 2.16.0

The official, opinionated, batteries-included toolset for efficient Redux development

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — configureStore and createSlice

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @reduxjs/toolkit@2.16.0`. Check required build scripts separately. Peer constraints: `{"react": "^16.9.0 || ^17.0.0 || ^18 || ^19", "react-redux": "^7.2.1 || ^8.1.3 || ^9.0.0", "@types/react": "*"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://redux-toolkit.js.org) · [Distribution](https://registry.npmjs.org/@reduxjs/toolkit/-/toolkit-2.16.0.tgz) · [Repository terms](https://raw.githubusercontent.com/reduxjs/redux-toolkit/master/LICENSE)
