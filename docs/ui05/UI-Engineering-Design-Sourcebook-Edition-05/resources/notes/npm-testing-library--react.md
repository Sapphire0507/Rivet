# @testing-library/react · 16.3.3

Simple and complete React DOM testing utilities that encourage good testing practices.

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — render and screen.getByRole

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @testing-library/react@16.3.3`. Check required build scripts separately. Peer constraints: `{"react": "^18.0.0 || ^19.0.0", "react-dom": "^18.0.0 || ^19.0.0", "@types/react": "^18.0.0 || ^19.0.0", "@types/react-dom": "^18.0.0 || ^19.0.0", "@testing-library/dom": "^10.0.0"}`. Runtime constraints: `{"node": ">=18"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/testing-library/react-testing-library#readme) · [Distribution](https://registry.npmjs.org/@testing-library/react/-/react-16.3.3.tgz) · [Repository terms](https://raw.githubusercontent.com/testing-library/react-testing-library/main/LICENSE)
