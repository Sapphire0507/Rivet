---
name: 16-redesign-and-migration
description: Use to change an existing surface without losing behavior.
---
# Redesign and migration

Load to change an existing surface without losing behavior. Start with the closest existing screen and its current behavior.

## Field exercise
Record URLs, focus destinations, permission cases, storage and analytics before changing layout. Replace one route under a reversible switch using the same data adapter. Compare old deep links and saved drafts against both versions before removing the old path.

## 29 — Redesign existing interfaces

Preserve working behavior and improve design in measured passes. Do not replace functional code to chase a screenshot.

### Implementation procedure

Audit current routes and capture baseline. Inventory interaction contracts, data, dependencies and accessibility. Prioritize severity; repair P0/P1 first. Set tokens and composition, then add motion selectively. Review diffs, maintain stable APIs and test after each pass. Use the merged redesign diagnostic below; no separate appendix is required.

### Worked example

A cluttered dashboard can become a two-region workspace without rewriting its backend. Keep filters, deep links, permissions, sorting and selection; only change presentation and add validated interactions.

### Decision and implementation details

Before redesign freeze the existing contract: routes, data schema, actions and tests. Capture screenshots and make an issue register. Identify one or two high-impact layout problems before changing colors; keep good patterns. Implement in passes that are reversible. Verify after each pass and avoid replacing entire app if a localized composition fix is enough.

### Common failure and repair

Failure pattern: rewrite an existing functional project into a new template with pretty cards but remove settings and persistence. Repair by restoring contracts, using the original data layer, and limiting changes to the requested scope.

### Acceptance criteria

Compare before/after screenshots with same data and viewport. Run regression tests. Confirm no feature was silently removed and no hidden mock path added.

### Merged Edition 02 redesign diagnostics (unique procedures, not a second protocol)

**Pass A — establish the baseline.** Identify the product, audience, primary task, business goal and requested scope. Distinguish a visual refresh from a functional redesign. When intent is unclear, infer conservatively from existing routes and copy; record assumptions. Do not fabricate metrics, testimonials or product capabilities. Read README, package manifest, lockfile, routing, shared components, styling configuration, tokens, assets, API contracts and tests. Identify client/server boundaries, existing animation engines, responsive breakpoints and theme variants. Inspect uncommitted changes and avoid overwriting unrelated work. Never replace a working application with a static mockup. If browser tools exist, start the app and capture representative pages at 390, 768 and 1440 CSS pixels (example widths). Record loading, populated, empty, error and disabled states. Exercise key journeys; save screenshots, console output and baseline performance observations. If execution is unavailable, perform a code-based audit and label visual conclusions as unverified. Make a route and interaction inventory: navigation, authentication, submissions, validation, sorting, filters, dialogs, persistence, keyboard shortcuts and API calls. Preserve handlers, data contracts, form names, focus behavior, deep links and permissions. Use a narrow, reversible diff; do not change backend logic or remove features to simplify styling.

**Pass B — audit.** Inspect whether users know where they are, what happened and how to recover. Check terminology, predictable patterns, undo or cancel, error prevention, recognition over recall, efficient common tasks, relevant content, actionable errors and contextual help. A heuristic review identifies likely problems; it does not prove user satisfaction. Trace the eye from page title to primary action and supporting content. Look for inconsistent scale, competing focal points, weak contrast, uneven alignment and unclear grouping. Mark what already works. Review real content at realistic lengths, not just a tidy demo state. Record route, observation, impact, repair, verification; P0/P1 as defined in AGENTS.md. Example: /pricing, primary CTA blends into secondary actions, P2, introduce one accent-filled action and quieter alternatives, verify screenshots and keyboard focus. Avoid claims such as “conversion increased” without data.

**Pass C — repair and refine.** Preserve the existing brand unless redesign is requested; solve layout and content before color or motion. Use content-driven breakpoints; uniform records may use a plain responsive grid. For motion, scroll and performance diagnostics consult skills 05/06 and chapter 24, not a separate appendix.

**Existing landing page.** Audit headline clarity, CTA prominence, trust evidence and content sequence. Improve composition and spacing before adding motion. Pick one hero effect, one reveal family and restrained CTA feedback. Keep the initial headline visible and product imagery responsive. Verify scroll position and purchase/contact links.

**Existing SaaS dashboard.** Prioritize navigation, filters, readable data, density, loading/error states and consistent controls. Animate changed values, expanded panels and selection transitions only when useful. Avoid animated backgrounds behind tables and charts. Keep sorting/filtering behavior and row identity stable; verify empty states and long values.

**Existing portfolio or creative site.** Preserve content and contact routes. Strengthen project hierarchy, image crops, captions and the visual narrative. Use one scroll-linked technique or image transition to express identity. Keep navigation accessible without pointer gestures and ensure work samples remain legible without effects.

**Existing forms and checkout.** Keep labels, validation, error summaries and submit status clear. Use subtle focus and success transitions, not fake progress or celebratory effects before server confirmation. Preserve input values and prevent accidental double submission. Test keyboard, touch, invalid input, network failure and retry.

**Existing AI workspace.** Keep conversation history, cancellation, streaming states, file attachment feedback and input focus functional. Use restrained progress indicators tied to genuine activity. Avoid flashing each token or repeatedly animating the entire conversation. Test long output, error recovery, scrolling and mobile composer behavior.

**Pass D — verify.** verify regression, accessibility, performance and visual consistency. After each pass review the diff and retain the previous working behavior. Do not stop at a design proposal if implementation was requested and tools permit it. Run existing build, lint, typecheck and tests using project scripts. Verify primary journeys at desktop and mobile widths; keyboard focus, reduced motion, long text, loading/error/empty states, route changes and theme variants. Compare screenshots against baseline and inspect browser console. Check source licenses and dependency changes. Remove unused assets and effects. Keep screenshot and test evidence proportional to the tier. Restore lost behavior before declaring polish.

## Apply and verify
Use [B02](../../recipes/B02.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
