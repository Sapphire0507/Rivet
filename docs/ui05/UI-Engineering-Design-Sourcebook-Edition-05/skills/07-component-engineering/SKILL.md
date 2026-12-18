---
name: 07-component-engineering
description: Use to define component contracts, overlays or variants.
---
# Component engineering

Load to define component contracts, overlays or variants. Start with the closest existing screen and its current behavior.

## Field exercise
Write a state and ownership table before exposing props. A controlled selection emits the proposed ID. The parent commits it only after validation. Forward ref and event handlers to one real control. Test a disabled trigger, removed opener and nested portal before exposing composition slots.

## 15 — Component system and tokens

A design system is an agreement about behavior and appearance, not a gallery of components.

### Implementation procedure

Start with semantic tokens, then base primitives, composed patterns and feature components. Prefer one accessible primitive system. Define variants with constrained props; avoid ad hoc class overrides in feature files. Keep business logic outside decorative wrappers. Establish controlled/uncontrolled contracts and stable IDs.

### Worked example

Use Button variants primary, secondary, quiet and destructive; add size and pending semantics. Use an EventCard composition only where event context requires it, not as a generic wrapper around everything.

### Decision and implementation details

Use three layers: primitive (Button), reusable pattern (ConfirmDialog, FieldGroup), feature (DeleteProjectDialog). Keep the primitive independent of domain data; the feature owns validation and mutations. Use semantic variants rather than raw styling props where possible. Add a Storybook or dev-only route for visual states if project complexity justifies it. Record every new dependency and remove unused generated files.

### Common failure and repair

Failure pattern: copying 20 components from different libraries yields several incompatible theme systems and focus implementations. Repair by selecting one compatible base, migrating tokens, and using original feature compositions over the base.

### Acceptance criteria

Review 5 routes for duplicated implementations, inconsistent tokens and missing variants. Run keyboard tests on base components before reusing them.

## 18 — Spatial continuity and overlays

Users should understand where an element came from and where it went.

### Implementation procedure

Prefer native or established accessible dialog/popover primitives. Align transform origin to trigger when appropriate. Keep a single focus owner, portal layering and backdrop behavior. Use layout animation only for geometry changes and avoid conflicting transforms. For shared layouts use stable identifiers and correct scoping.

### Worked example

A project row opens a detail inspector; related title and icon carry through. On narrow devices the inspector becomes a sheet. Escape closes and returns focus to the row.

### Decision and implementation details

Distinguish menu, popover, tooltip, nonmodal inspector and modal dialog by behavior rather than visual shape. Menus handle actions; popovers contain lightweight interactive content; tooltips are brief supplementary labels; modals block background interaction. Use aria and focus rules appropriate to each. Shared-layout animation may connect origin and destination, but must not disrupt focus or scrolling.

### Common failure and repair

Failure pattern: modal appears from a tiny button but focus remains behind backdrop. Repair with established dialog primitives, correct initial focus, contained tab order, Escape and restored focus; add motion only after those checks pass.

### Acceptance criteria

Exercise overlapping menus, nested popovers, Tab loops, Escape, backdrop, scrolling and focus after deletion. Reduced motion may use instant placement.

## Apply and verify
Use [B17](../../recipes/B17.md) as a worked screen and [Composition examples](../../templates/react-patterns.tsx) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
