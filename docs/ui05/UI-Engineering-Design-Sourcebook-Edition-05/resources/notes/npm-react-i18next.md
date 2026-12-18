# react-i18next · 18.0.3

Internationalization for react done right. Using the i18next i18n ecosystem.

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view react-i18next@18.0.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"react": ">= 18.0.0", "i18next": ">= 27.0.1", "typescript": "^5 || ^6 || ^7", "@types/react": "*"}`. Runtime constraints: `{"node": ">=22"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/i18next/react-i18next) · [Distribution](https://registry.npmjs.org/react-i18next/-/react-i18next-18.0.3.tgz) · Repository terms unresolved.
