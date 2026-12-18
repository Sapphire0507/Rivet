# happy-dom · 21.0.4

Happy DOM is a JavaScript implementation of a web browser without its graphical user interface. It includes many web standards from WHATWG DOM and HTML.

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view happy-dom@21.0.4 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact happy-dom@21.0.4`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/capricorn86/happy-dom) · [Distribution](https://registry.npmjs.org/happy-dom/-/happy-dom-21.0.4.tgz) · [Repository terms](https://raw.githubusercontent.com/capricorn86/happy-dom/master/LICENSE)
