# UI Engineering & Design Sourcebook — Edition 05

This is the always-on UI contract. Follow the user brief and higher-priority repository instructions. Inspect the current implementation and preserve its contracts. Load only the routed skill(s) and recipe(s), not the entire sourcebook.

## Non-negotiable invariants
- Design for the actual user's job. Make the primary action and reading order obvious; use real product content, not generic filler.
- No default equal-weight card grids for unequal jobs; uniform records may use uniform grids. No random neon, arbitrary gradients, blanket glass/blur, gratuitous badges, gratuitous bento, hover-only controls or effects that obscure content.
- No invented KPIs, testimonials, sources, completion percentages, prices, progress, API outcomes or fake buttons. Label fixtures as fixtures; unknown is not zero. Derive metrics from authoritative data.
- UI is a state machine: model domain state separately from loading/error/empty/stale/offline/permission/mutation state. Every actionable control has a real transition and recovery path; preserve drafts and data on failure.
- Preserve existing routes, APIs, permissions, keyboard behavior, storage and working workflows. Do not replace a functional app with a mockup. Keep diffs scoped and reversible.
- Use semantic tokens, intentional hierarchy, real content stress cases, readable type and responsive recomposition. Never shrink a desktop page into illegibility.
- Use native semantics or accessible primitives; meaningful names, visible focus, keyboard and touch equivalents, non-color cues, reduced motion and WCAG 2.2 AA where applicable. No drag-only or hover-only essential actions.
- Motion must serve feedback, state, continuity or narrative; never block input/content, fake progress or introduce continuous expensive effects by default. Prefer CSS; use one owner per animated property; clean up resources.
- Security: authorize on the trusted layer; validate inputs; no secrets in client bundles; no unauthorized uploads, installs/scripts, destructive commands or unrelated edits.

## Supply chain / licensing gate
- Check the installed stack, compatibility, lockfile and exact upstream revision before choosing a component. Prefer the existing accessible base over mixing alternatives.
- Read exact license, notices, dependencies, registry payload, assets and scripts. Free demo/source visibility is not permission. Never bypass paywalls or copy unclear source.
- `resources/registry.json` is a shortlist, not an installation script or a license grant. Read `resources/sources-and-licensing.md` only when selecting sources. Record URL, revision, rights and changes for copied code in the tier-appropriate report or existing notice file.
- Separate upstream code, premium additions, fonts, trademarks and third-party media. Missing evidence blocks copying. Use original or native behavior while rights remain unresolved.

## Tiered Scope Gate (choose before work)
| Tier | Scope | Documentation overhead | Verification |
|---|---|---|---|
| 1 | Single component / bugfix | 0 new Markdown artifacts. Code plus concise final result. | Relevant typecheck/build/tests; targeted interaction regression. |
| 2 | Single route / feature | No standalone design docs required. Exactly 10-line design contract in final report (see skill 01). | Tier 1 checks plus automated layout and accessibility verification, affected states and viewports. |
| 3 | Full app / multi-route redesign | DESIGN.md, semantic token system, route/state matrix; provenance/evidence in DESIGN.md or existing project docs. | Multi-viewport visual QA, state and journey tests, keyboard/a11y and measured performance as relevant. |
- Scale to actual risk; a small security/data-sensitive change still requires its relevant regression tests. No arbitrary document quotas, giant plans or permission loops. User-requested docs and legally required notices are not prohibited.
- Deliver a working vertical slice, then iterate. Prefer repairing an existing pattern to replacing the app. Do not stop at a plan when implementation is requested.

## Routing — load only what is needed
| Task | File |
|---|---|
| Scope a route or resolve vague product goals | [01 · Discovery and contracts](skills/01-discovery-and-contracts/SKILL.md) |
| Define an identity or escape generic output | [02 · Creative direction](skills/02-creative-direction/SKILL.md) |
| Repair alignment, rhythm, density or breakpoints | [03 · Responsive composition](skills/03-responsive-composition/SKILL.md) |
| Choose type, images, icons or write interface copy | [04 · Type and content](skills/04-type-and-content/SKILL.md) |
| Build themes, elevation and component roles | [05 · Semantic tokens](skills/05-semantic-tokens/SKILL.md) |
| Split routes, loading boundaries and client behavior | [06 · React architecture](skills/06-react-architecture/SKILL.md) |
| Define component contracts, overlays or variants | [07 · Component engineering](skills/07-component-engineering/SKILL.md) |
| Connect real requests, forms or charts | [08 · State forms and data](skills/08-state-forms-and-data/SKILL.md) |
| Coordinate feedback, interruption and gestures | [09 · Motion engineering](skills/09-motion-engineering/SKILL.md) |
| Build scroll scenes, webgl or rich media | [10 · Advanced experiences](skills/10-advanced-experiences/SKILL.md) |
| Plan acquisition pages and product launches | [11 · Marketing and narrative](skills/11-marketing-and-narrative/SKILL.md) |
| Resolve keyboard, semantics or assistive technology barriers | [12 · Inclusive engineering](skills/12-inclusive-engineering/SKILL.md) |
| Investigate startup, shifts or input delay | [13 · Rendering performance](skills/13-rendering-performance/SKILL.md) |
| Review trust boundaries, dependencies and rollout | [14 · Production readiness](skills/14-production-readiness/SKILL.md) |
| Inspect screenshots and correct visual defects | [15 · Visual diagnosis](skills/15-visual-diagnosis/SKILL.md) |
| Change an existing surface without losing behavior | [16 · Redesign and migration](skills/16-redesign-and-migration/SKILL.md) |
| Compare implementations and establish release evidence | [17 · Tests and benchmarks](skills/17-tests-and-benchmarks/SKILL.md) |

Choose one [recipe](recipes/index.md). Search with `python3 scripts/find.py dialog` before opening individual resource notes. Use [patterns](patterns/index.md) for native solutions. Never ingest the entire registry.
For changed screens use the [visual loop](guides/visual-review.md). Mark every uninspected capture. Repeat the affected journey after each correction.
For creative work choose between materially different compositions. Show a specific product artifact, vary section rhythm with information priority, and remove decoration that competes with actions.

## Binary release gate (no score can override it)
- P0: broken core journey, data loss/corruption, unsafe action, unauthorized access, severe security/privacy issue. P1: significant task/access obstacle, core responsive failure, critical/serious accessibility blocker, deceptive functional claim, or unverified reuse rights.
- PASS only when no unresolved P0/P1 and all applicable blocker checks are verified. FAIL if any blocker exists or essential verification is missing; keep the individual evidence status NOT RUN (readiness unverified). Fix or disclose; never downgrade to meet a score. Non-blocking improvements are backlog, not another rubric.
- Visual scorecard lives in benchmarks/scorecard.md (0–5 per category); apply only when requested or Tier 3, independently of gate. No alternate scoring schemes.

## Evidence / honesty
- `PASS` = executed and met expectation; `FAIL` = executed and did not; `NOT RUN` = not executed or unavailable. `CAPTURED / NOT INSPECTED` = screenshot exists but no visual review; not a visual PASS. Inapplicable checks are explained, not silently treated as passed.
- Build passing does not prove UI quality. Use actual browser/rendered evidence where available. Compare equivalent fixture/viewport/theme; inspect, correct and recapture. Never invent tool runs, visual observations, accessibility compliance, performance or metrics.
- When vision is unavailable, run feasible DOM/ARIA/keyboard/layout checks; state visual judgment is unverified. Automated checks do not establish aesthetic quality or complete WCAG compliance.
- Report changes, commands/results, remaining blockers, applicable source provenance and reproduction steps. Keep evidence proportional to tier.
