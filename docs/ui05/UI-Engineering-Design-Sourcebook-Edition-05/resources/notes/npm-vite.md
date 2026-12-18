# vite · 8.4.4

Native-ESM powered web dev build tool

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — defineConfig and build

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact vite@8.4.4`. Check required build scripts separately. Peer constraints: `{"tsx": "^4.8.1", "jiti": ">=1.21.0", "less": "^4.0.0", "sass": "^1.70.0", "yaml": "^2.4.2", "stylus": ">=0.54.8", "terser": "^5.16.0", "esbuild": "^0.27.0 || ^0.28.0", "sugarss": "^5.0.0", "@types/node": "^20.19.0 || >=22.12.0", "sass-embedded": "^1.70.0", "@vitejs/devtools": "^0.7.1 || ^0.8.0 || ^0.9.0"}`. Runtime constraints: `{"node": "^20.19.0 || >=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://vite.dev) · [Distribution](https://registry.npmjs.org/vite/-/vite-8.4.4.tgz) · [Repository terms](https://raw.githubusercontent.com/vitejs/vite/main/LICENSE)
