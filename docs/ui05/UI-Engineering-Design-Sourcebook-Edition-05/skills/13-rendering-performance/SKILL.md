---
name: 13-rendering-performance
description: Use to investigate startup, shifts or input delay.
---
# Rendering performance

Load to investigate startup, shifts or input delay. Start with the closest existing screen and its current behavior.

## Field exercise
Record the first image request, decoded dimensions and actual display slot. Check whether CSS or a script delays discovery. Replace a late background with a sized image where meaningful. Compare cold loads under identical throttling and inspect interaction traces separately.

## 24 — Performance and visual stability

Perceived speed is part of design. Fast-looking transitions cannot repair slow interaction.

### Implementation procedure

Measure before adding dependencies. Prefer CSS transform/opacity where appropriate, batch layout reads/writes, avoid excessive blur and layer creation, lazy-load expensive route-specific assets, reserve media dimensions and stop invisible loops. Use loading UI only where genuine work is pending. Compare lab runs under equivalent conditions.

### Worked example

A heavy chart library can load only on analytics route; schedule and tasks remain responsive. Use static SVG instead of a continuous shader on an integrated GPU.

### Decision and implementation details

Build a budget table by route: JS transferred, image/model bytes, time to usable state, layout stability, memory after route changes, and frame behavior during interaction. Set project-specific targets and compare like-for-like traces. Use route splitting, responsive images and stable skeleton dimensions. A light device should receive the core functionality before decoration.

### Common failure and repair

Failure pattern: user waits for animation libraries and 3D assets before reading the headline or clicking a button. Repair with semantic content first, lazy-loaded enhancements and static fallback.

### Acceptance criteria

Check initial and route-specific bundles, network waterfall, console, layout shifts, frame trace and memory. Good field Core Web Vitals: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1 at 75th percentile; lab results are not field proof.

## Apply and verify
Use [B14](../../recipes/B14.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
