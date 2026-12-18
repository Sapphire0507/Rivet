---
name: 09-motion-engineering
description: Use to coordinate feedback, interruption and gestures.
---
# Motion engineering

Load to coordinate feedback, interruption and gestures. Start with the closest existing screen and its current behavior.

## Field exercise
Run a reorder twice before settling. Measure stable IDs before the change and translate each surviving node from its old rectangle. Cancel obsolete animations, keep pointer movement on a different wrapper, and announce the final position once. Provide Move up and down.

## 16 — Motion direction and timing

Motion must explain state, continuity, attention or identity. A signature effect is deliberate and uncommon.

### Implementation procedure

For each transition record trigger, initial state, final state, duration/easing, interruption and reduced-motion fallback. Start with 80–150ms press, 120–200ms hover, 150–250ms local state, 200–350ms panel and 400–700ms expressive entrance. Use shortest useful duration; tune by interaction and travel distance. Do not make actions wait for animation.

### Worked example

When an event moves from the list into a detail panel, preserve its identity and use a short shared-layout transition; on mobile use a simpler slide or fade. Do not replay every card entrance on navigation.

### Decision and implementation details

Design motion for an event, not for every element. Map press to tactile feedback, selection to subtle highlight movement, expanding detail to continuity, and new content to a modest reveal. Make transition interruptible and preserve direction. Use velocity-based springs only where they feel physical; for ordinary UI a short ease-out is often enough. For dense tables, favor immediate data updates with brief status changes.

### Common failure and repair

Failure pattern: page load waits for stagger of 20 cards. Repair by keeping critical content visible, limiting stagger to a small nonessential group, and disabling repeated entrance on routine navigation.

### Acceptance criteria

Test rapid toggles, reverse direction, interrupted drag and reduced motion. Essential content visible with CSS animations disabled.

## 17 — Microinteractions and feedback

Interaction quality is judged on the tenth use, not the first demo.

### Implementation procedure

Design hover, focus, press, pending, success, disabled and error feedback. Use local motion, tactile color shifts, clear labels and short transitions. Reserve celebrations for genuine milestones. Keep interactions interruptible. Ensure touch devices do not depend on hover.

### Worked example

A task checkbox changes checkmark and status on success; undo remains visible. A save button shows a pending label, preserves width, and returns to usable state on failure.

### Decision and implementation details

Create a matrix for frequent controls. Press feedback must be fast; pending should reserve label width or include a stable spinner location; error retains actionable information. Use undo when the action can be safely reversed. Avoid toast flooding from repeated updates; group or replace messages and maintain a persistent error area when a task cannot proceed.

### Common failure and repair

Failure pattern: hovering a card makes its layout move, changing the click target. Repair by animating color or an internal decorative layer; preserve hit region, keyboard focus and touch behavior.

### Acceptance criteria

Repeat 20 times, keyboard and touch included. No jitter, focus loss, phantom clicks or unexpected scroll. A toast is not the only error message.

## One timing vocabulary
Use the timing ranges in Chapter 16 as editorial defaults, not standards. Stagger 30–60ms with bounded total; ease-out entrance, ease-in departure, balanced easing within a screen. Springs only for tactile/spatial behavior. Make effects interruptible; avoid repeated entrances and looping text.

One owner per transform/property; use nested wrappers if layout and decoration differ. CSS for simple interaction, Motion for state/layout, GSAP for coordinated timelines only when justified. Respect OS reduced motion in CSS, JS, canvas and media; MotionConfig alone is insufficient. Pause/stop/hide automatic motion as applicable under WCAG 2.2.2; avoid flashing; prefer opt-out of interaction animation (2.3.3 is AAA). Keep semantics and information in the static fallback. For overlays see React template and test Escape, focus trap, restoration and repeated open/close.

## Apply and verify
Use [B03](../../recipes/B03.md) as a worked screen and [Motion implementation](../../templates/motion.ts) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
