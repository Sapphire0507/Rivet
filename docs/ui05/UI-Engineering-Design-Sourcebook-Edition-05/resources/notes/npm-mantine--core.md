# @mantine/core · 9.9.1

React components library focused on usability, accessibility and developer experience

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view @mantine/core@9.9.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @mantine/core@9.9.1`. Check required build scripts separately. Peer constraints: `{"react": "^19.2.0", "react-dom": "^19.2.0", "@mantine/hooks": "9.9.1"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://mantine.dev/) · [Distribution](https://registry.npmjs.org/@mantine/core/-/core-9.9.1.tgz) · [Repository terms](https://raw.githubusercontent.com/mantinedev/mantine/master/LICENSE)
