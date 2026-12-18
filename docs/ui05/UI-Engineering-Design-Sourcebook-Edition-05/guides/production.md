# Ship one route safely

## Ownership map

Keep route parsing and access checks at the entry. A feature owns domain transitions, query keys and view adapters. Shared primitives own keyboard behavior, slots and theme roles. The server owns permissions, validated writes and any secret. A cache key must include account scope, resource, parameters and version. Evict sensitive entries at logout. Never share authenticated HTML in a public cache.

1. Validate route parameters and authorize the object server-side. Return a minimum view model. Preserve a safe internal return route. Define empty, forbidden and unavailable separately.
2. Keep the initial HTML deterministic. Pass timestamps in a stable representation, isolate local time formatting until hydration and avoid random IDs during render. A theme prepaint script must agree with the hydrated root and comply with the site's content policy. Use a nonce or a server-selected theme where appropriate.
3. Place Suspense around the smallest lazy subtree. A normal fetch in an effect still needs explicit loading state. Use an error boundary for rendering faults, catch event and transport failures in their owners, and distinguish retryable reads from uncertain writes. The [route template](../templates/route.tsx) illustrates this split.
4. Normalize data at the adapter. Cancel obsolete reads and ignore their completions. Reconcile writes with a server reference and revision. An aborted request can still have committed. Use an idempotency key for retried operations and validate the final state server-side. See [transaction](../templates/transaction.mjs).
5. Leave editable form values in a stable parent when changing steps. Validate during submission on both ends. Return field errors by stable key and keep the original draft. Back and forward navigation should restore applied filters without exposing sensitive values in URLs.

## Trust and delivery checks

- Render untrusted text as text. For necessary rich HTML, use a maintained allowlist sanitizer, constrain URL schemes and isolate embeds. Treat generated Markdown, tool output and imported files as hostile. Do not pass arbitrary markup through raw HTML sinks.
- Enforce object authorization, CSRF defenses for cookie-authenticated writes, secure session cookies and deliberate CORS policy at the server. Validate upload limits and file types on the server. Keep credentials and private data out of logs, client environment values and public source maps.
- For indexable routes use a unique title, descriptive heading, canonical URL and accurate social preview. Structured data must reflect visible facts. Serve meaningful HTTP status codes. Private content needs authorization regardless of robots directives.
- Split optional editors, charts and scenes by route or intent. Compare compressed route bytes and the longest task against the previous build. Reserve media dimensions. Measure real-user LCP, INP and CLS separately at p75 by device class when data exists. Lab traces are diagnostic.
- Stage the release against the production base path. Test direct loads, stale HTML referencing older assets, service worker updates, cache invalidation and rollback. Keep prior assets through the rollout window. Version local storage with a recoverable migration. Rehearse rollback without erasing newer drafts.

## Evidence to retain

Record build ID, route, fixture scope, browser and device, timing method, observed failure, correction, unresolved risks, release owner and rollback target. Use sanitized traces. Consult [primary references](../resources/standards.md) when requirements depend on platform behavior.
