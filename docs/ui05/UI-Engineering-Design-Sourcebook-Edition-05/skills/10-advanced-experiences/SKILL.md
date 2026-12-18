---
name: 10-advanced-experiences
description: Use to build scroll scenes, WebGL or rich media.
---
# Advanced experiences

Load to build scroll scenes, WebGL or rich media. Start with the closest existing screen and its current behavior.

## Field exercise
Put the product specification and poster in the first response. Attach a renderer only after intent or visibility. Record frame time before enabling shadows, pause offscreen, simulate lost context and switch back to the poster without losing the selected option.

## 19 — Scroll and narrative choreography

Scroll effects are a storytelling technique, not a default navigation system.

### Implementation procedure

Write the story in semantic DOM order first. Map each scene to scroll progress only when needed. Avoid hijacking wheel or touch; allow keyboard and find-in-page. Reserve pin space, measure after fonts/media settle, and scope timeline cleanup. Use fewer scenes than effects.

### Worked example

A product reveal starts with a normal hero and progressively exposes materials during a three-part scroll narrative. The purchasing information remains reachable without animation. On mobile use stacked imagery instead of a long pinned sequence.

### Decision and implementation details

Storyboard scenes with narrative purpose, entering/exiting state, scroll range, DOM text and fallback. Use normal flow unless pinning genuinely improves comprehension. Reserve layout space and respect document scroll. If a model drifts, diagnose parent transforms, pin spacing, camera target and coordinate systems before adjusting offsets. Test mobile browser chrome and orientation changes.

### Common failure and repair

Failure pattern: wheel hijack makes content hard to reach and scroll-linked animation jumps on resize. Repair with a normal scroll path, measured refresh and simple stacked fallback.

### Acceptance criteria

Scroll forward, backward and fast; resize mid-scene; test anchor links, refresh at midpage and reduced motion. No drifting object center or scroll traps.

## 20 — 3D, shaders and progressive enhancement

Use real 3D when spatial manipulation or storytelling benefits. Do not make everyday application work depend on a GPU.

### Implementation procedure

Choose CSS for simple depth, SVG for diagrams, Canvas for many lightweight marks, WebGL/R3F for actual 3D. Set a performance tier and static fallback. Cap device pixel ratio after profiling, pause offscreen rendering, dispose textures/materials/geometries, and avoid expensive full-screen shaders behind controls.

### Worked example

A speaker product reveal uses a model with stable camera target and light setup. The product title and controls are DOM. LifeOS's calendar needs no WebGL; an optional visualization can be SVG.

### Decision and implementation details

Start with a poster and 2D approximation, then quantify what 3D adds. Use separate renderer and application layers; choose physically plausible lighting and material only when relevant. Keep geometry/textures economical, lazy-load scene, and configure a measured frame budget. Disable decorative effects during interaction if necessary. Preserve GPU-independent controls and content.

### Common failure and repair

Failure pattern: full-screen shader runs continuously behind a dashboard and throttles input. Repair by removing it, replacing with CSS/SVG, or confining it to an optional scene with pause and fallback.

### Acceptance criteria

Test disabled WebGL, context loss, device resize, reduced motion, CPU throttling and low-power hardware. Monitor frame time and memory through route changes.

## GPU and scroll budget
Example starting budget, not measured guarantees: cap DPR at 1–1.5 on weak hardware; aim for responsive input and 60fps where hardware permits, degrade to 30fps/static if needed. Limit texture bytes, draw calls, triangle count and particles after profiling. Measure GPU/CPU frames, memory, network and input; avoid loading decoration before DOM content. Use `frameloop="demand"` for static R3F scenes where applicable; invalidate on interaction, pause when offscreen, dispose owned resources (not shared cached assets). Avoid forcing WebGL on dashboards.

Pinned-scene drift repair: inspect overflow ancestors, transforms on pin parents, pin spacing, font/media load, resize, transform origins and competing transforms. Separate canvas layout from model transforms; keep camera target stable; animate local coordinates; refresh after layout changes; test reverse scroll and resize. Use GSAP `matchMedia`/`context` cleanup and only register required plugins. No scroll hijack. Static poster and DOM narrative are first-class fallbacks for WebGL failure, reduced motion and slow devices.

References: [GSAP ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/), [R3F performance](https://r3f.docs.pmnd.rs/advanced/scaling-performance). Check licenses via skill 14 before integration.

## Apply and verify
Use [B12](../../recipes/B12.md) as a worked screen and [Technique selector](../../guides/advanced.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
