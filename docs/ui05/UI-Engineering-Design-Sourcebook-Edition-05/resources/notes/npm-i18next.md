# i18next · 27.2.13

Your site or app in more languages. Every text in a plain file in your repo.

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — init, t and changeLanguage

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"typescript": "^5 || ^6 || ^7"}`. Runtime constraints: `{"node": ">=22"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://www.i18next.com) · [Distribution](https://registry.npmjs.org/i18next/-/i18next-27.2.13.tgz) · Repository terms unresolved.
