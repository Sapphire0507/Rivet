# astro · 7.5.2

Astro is a modern site builder with web best practices, performance, and DX front-of-mind.

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view astro@7.5.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact astro@7.5.2`. Check required build scripts separately. Peer constraints: `{"@astrojs/markdown-remark": "^7.3.0"}`. Runtime constraints: `{"npm": ">=9.6.5", "node": ">=22.23.4", "pnpm": ">=7.1.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://astro.build) · [Distribution](https://registry.npmjs.org/astro/-/astro-7.5.2.tgz) · [Repository terms](https://raw.githubusercontent.com/withastro/astro/main/LICENSE)
