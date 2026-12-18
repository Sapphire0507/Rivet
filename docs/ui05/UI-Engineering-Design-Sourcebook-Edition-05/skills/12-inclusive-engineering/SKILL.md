---
name: 12-inclusive-engineering
description: Use to resolve keyboard, semantics or assistive technology barriers.
---
# Inclusive engineering

Load to resolve keyboard, semantics or assistive technology barriers. Start with the closest existing screen and its current behavior.

## Field exercise
Follow one invalid submission without a mouse. Focus a linked error summary after submit, preserve prior answers and associate each field with its hint and error. Confirm reading order with a screen reader. Retry with forced colors, zoom and a virtual keyboard.

## 23 — Inclusive design and accessibility

Accessible behavior must be designed from the start; aesthetic polish does not compensate for exclusion.

### Implementation procedure

Use semantic landmarks and native controls when possible. Implement keyboard interactions from WAI-ARIA APG, visible unobscured focus, correct labels, logical order, reduced motion and non-color cues. Consider screen reader announcements and live region restraint. Support zoom and reflow; verify target sizes and contrast.

### Worked example

A drag-only timetable event also has a Move action and a date/time editor. A chart has a meaningful title and accessible summary. A dialog announces its name and restores focus.

### Decision and implementation details

Perform a keyboard script: navigate from first focusable element, open all overlays, activate controls with keyboard, dismiss, return focus, operate drag alternatives and reach the end. Inspect screen-reader accessible names, not just visual labels. Test color and target contrast in all states; ensure text scales without clipping. Check user motion preference in CSS and JS separately.

### Common failure and repair

Failure pattern: icon-only buttons have tooltip but no accessible name; chart information only appears on mouse hover. Repair with labels, keyboard-operable data interaction and accessible text summary.

### Acceptance criteria

WCAG 2.2 AA as applicable, 24×24 CSS px target criterion subject to exceptions; use 44×44 where practical. Automated axe is a supplement, not proof of compliance. Test keyboard and at least critical screen-reader paths where available.

## Apply and verify
Use [B15](../../recipes/B15.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
