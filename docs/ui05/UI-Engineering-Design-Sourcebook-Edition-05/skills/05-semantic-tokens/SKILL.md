---
name: 05-semantic-tokens
description: Use to build themes, elevation and component roles.
---
# Semantic tokens

Load to build themes, elevation and component roles. Start with the closest existing screen and its current behavior.

## Field exercise
Trace a destructive button through base, interaction and disabled states on both themes. A danger background and matching ink form a pair. Alias the pair together at the component boundary. Check actual composited pixels where a translucent panel overlaps photography.

## 08 — Color and contrast

Use color to convey role, state or brand; avoid rainbow dashboards unless categorical encodings require it.

### Implementation procedure

Define canvas, surface, raised, border, foreground, muted, accent, accent-foreground, focus, danger, warning and success tokens. Add semantic pairs for backgrounds and text. Design light and dark themes intentionally, not by inverting. Verify actual foreground/background contrast. Use icons, labels or patterns as redundant status signals.

### Worked example

In a neutral workspace use one saturated accent for current selection and primary action; reserve red/amber/green for true semantic states. For charts assign categorical hues stable across views.

### Decision and implementation details

Build a role-by-state matrix: default, hover, pressed, selected, disabled, warning, error, success. Use role names, not color names, in component APIs. Compare accent coverage in a screenshot: if every element is saturated, no element is special. For dark UI, distinguish canvas and panel with luminance and border; for light UI, avoid an all-white flat sea by giving groups subtle structural separation.

### Common failure and repair

Failure pattern: red denotes both a category and errors; purple denotes both selected and decorative. Repair semantic collisions by giving category colors a separate palette and keeping status indicators explicitly labeled.

### Acceptance criteria

WCAG 2.2 AA target: 4.5:1 normal text, 3:1 qualifying large text and applicable non-text contrasts. Test focus on each background, disabled vs enabled, and status with grayscale.

## 09 — Surfaces, depth and shape

Surfaces communicate grouping and layer order. Too many nested cards erase the hierarchy.

### Implementation procedure

Assign canvas, panel, overlay and floating layers. Use borders for dense content and elevation primarily for overlays. Pick a restrained radius scale and consistent corner treatment. Use glass only when background contrast and device performance are verified; avoid nested shadows and full-screen blur.

### Worked example

A timetable is mostly a canvas with fine rules and colored event blocks. A selected event opens a raised inspector; the rest remains flat. A hero may use one dimensional product surface instead of multiple glowing cards.

### Decision and implementation details

Create a layer chart: canvas at base, ordinary surface with no shadow, selected surface with a subtle tint, floating overlay with stronger edge/elevation, modal with backdrop. Add depth only where it expresses relationship. Use consistent rounded corners on related controls, but avoid applying the largest radius to every region. Test surface contrast with the actual background and focus outline.

### Common failure and repair

Failure pattern: every nested panel is rounded and shadowed, so the user cannot distinguish dialog from content. Repair by flattening repeated sections, using one boundary for a group, and reserving stronger depth for overlays.

### Acceptance criteria

At rest, adjacent zones must be visually distinguishable. Dialog layering is clear; no shadow or border obscures focus rings. Remove one unnecessary wrapper from each repeated surface.

## Apply and verify
Use [B08](../../recipes/B08.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
