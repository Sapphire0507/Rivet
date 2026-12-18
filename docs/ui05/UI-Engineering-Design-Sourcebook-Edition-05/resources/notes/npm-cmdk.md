# cmdk · 1.1.1

Composable command menu, search input and keyboard selection for React.

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Command.Input and Command.List

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact cmdk@1.1.1`. Check required build scripts separately. Peer constraints: `{"react": "^18 || ^19 || ^19.0.0-rc", "react-dom": "^18 || ^19 || ^19.0.0-rc"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/pacocoursey/cmdk#readme) · [Distribution](https://registry.npmjs.org/cmdk/-/cmdk-1.1.1.tgz) · [Repository terms](https://raw.githubusercontent.com/pacocoursey/cmdk/main/LICENSE.md)
