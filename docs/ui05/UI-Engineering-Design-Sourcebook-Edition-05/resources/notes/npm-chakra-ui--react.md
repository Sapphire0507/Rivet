# @chakra-ui/react · 3.38.0

Responsive and accessible React UI components built with React and Emotion

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view @chakra-ui/react@3.38.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @chakra-ui/react@3.38.0`. Check required build scripts separately. Peer constraints: `{"react": ">=18", "react-dom": ">=18", "@emotion/react": ">=11"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://chakra-ui.com/) · [Distribution](https://registry.npmjs.org/@chakra-ui/react/-/react-3.38.0.tgz) · [Repository terms](https://raw.githubusercontent.com/chakra-ui/chakra-ui/main/LICENSE)
