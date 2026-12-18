# dompurify · 3.5.1

Sanitize HTML for a defined rendering context using a reviewed allowlist.

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — sanitize

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares (MPL-2.0 OR Apache-2.0). Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/cure53/DOMPurify) · [Distribution](https://registry.npmjs.org/dompurify/-/dompurify-3.5.1.tgz) · [Repository terms](https://raw.githubusercontent.com/cure53/DOMPurify/main/LICENSE)
