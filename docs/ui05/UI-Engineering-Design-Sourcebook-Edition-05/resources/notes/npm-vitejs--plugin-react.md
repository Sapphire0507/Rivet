# @vitejs/plugin-react · 6.3.1

The default Vite plugin for React projects

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view @vitejs/plugin-react@6.3.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @vitejs/plugin-react@6.3.1`. Check required build scripts separately. Peer constraints: `{"vite": "^8.0.0", "oxc-transform-react": ">=0.152.0 <0.157.0", "@rolldown/plugin-babel": "^0.1.7 || ^0.2.0 || ^0.3.0", "babel-plugin-react-compiler": "^1.0.0"}`. Runtime constraints: `{"node": "^20.19.0 || >=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/vitejs/vite-plugin-react/tree/main/packages/plugin-react#readme) · [Distribution](https://registry.npmjs.org/@vitejs/plugin-react/-/plugin-react-6.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/vitejs/vite-plugin-react/main/LICENSE)
