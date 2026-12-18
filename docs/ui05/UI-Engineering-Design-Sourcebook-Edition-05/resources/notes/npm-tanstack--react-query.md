# @tanstack/react-query · 5.108.8

Hooks for managing, caching and syncing asynchronous and remote data in React

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — QueryClient, useQuery and invalidateQueries

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tanstack/react-query@5.108.8`. Check required build scripts separately. Peer constraints: `{"react": "^18 || ^19", "@types/react": "^18 || ^19"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://tanstack.com/query) · [Distribution](https://registry.npmjs.org/@tanstack/react-query/-/react-query-5.108.8.tgz) · [Repository terms](https://raw.githubusercontent.com/TanStack/query/main/LICENSE)
