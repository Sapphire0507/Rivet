# styled-components · 6.7.0

Fast, expressive styling for React.

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view styled-components@6.7.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact styled-components@6.7.0`. Check required build scripts separately. Peer constraints: `{"react": ">= 16.8.0", "react-dom": ">= 16.8.0", "react-native": ">= 0.68.0", "css-to-react-native": ">= 3.2.0"}`. Runtime constraints: `{"node": ">= 16"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://styled-components.com) · [Distribution](https://registry.npmjs.org/styled-components/-/styled-components-6.7.0.tgz) · [Repository terms](https://raw.githubusercontent.com/styled-components/styled-components/main/LICENSE)
