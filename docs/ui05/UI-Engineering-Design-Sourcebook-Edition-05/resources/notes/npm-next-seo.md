# next-seo · 7.3.0

SEO plugin for Next.js projects

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view next-seo@7.3.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact next-seo@7.3.0`. Check required build scripts separately. Peer constraints: `{"next": ">=13.4.0", "react": ">=18.2.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/garmeeh/next-seo#readme) · [Distribution](https://registry.npmjs.org/next-seo/-/next-seo-7.3.0.tgz) · [Repository terms](https://raw.githubusercontent.com/garmeeh/next-seo/main/LICENSE)
