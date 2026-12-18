---
name: 03-responsive-composition
description: Use to repair alignment, rhythm, density or breakpoints.
---
# Responsive composition

Load to repair alignment, rhythm, density or breakpoints. Start with the closest existing screen and its current behavior.

## Field exercise
At 1024px subtract navigation, gutters and minimum inspector width from available space. If the remainder cannot hold the identity and action columns, move detail to a separate route or dialog first. Resize while focus is in that detail.

## 05 — Composition and visual hierarchy

Create a clear reading path using size, position, contrast and grouping. Avoid giving every module equal weight.

### Implementation procedure

Start with a grayscale layout. Establish one dominant region, an aligned secondary rail and supporting metadata. Use proximity to group related content; separate unrelated groups with space or a divider. Set a maximum text width and control horizontal rhythm. Use negative space as a structural tool rather than filler.

### Worked example

A dashboard's current task occupies a wide row; the next two activities are a compact list; weekly stats appear lower. A marketing page uses a large statement, product visual and compact proof, not six equal feature cards above the fold.

### Decision and implementation details

Run a squint test: view screenshot at quarter size and in grayscale. Identify which regions still dominate. Use a weighted layout (e.g. 2/3 primary, 1/3 supporting) rather than identical visual mass. Keep one major title, one key action and only necessary secondary metrics. Use strong alignment to unify sections with different shapes. Reserve whitespace around the focal region, not around every icon.

### Common failure and repair

Failure pattern: dashboard grid with six equal 280px cards, all same border and gradient. Repair by promoting the active workflow into a wide panel, placing supporting metrics in a thin strip or table, and replacing decorative boxes with rules and spacing.

### Acceptance criteria

At 25% screenshot scale the intended focal point remains clear. At full scale the action remains distinguishable without relying on color alone.

## 06 — Grid, alignment and density

A grid organizes relationships; it is not a mandate to wrap every item in a box. Choose density based on work frequency.

### Implementation procedure

Use a 4px base unit as a practical default with 8, 12, 16, 24, 32, 48, 64 spacing stops. Define container gutters, max widths and column spans. On wide screens use a predictable content grid; for forms use a readable single column; for tables allow horizontal scrolling in a clearly bounded region. Align text baselines and number columns.

### Worked example

A 1440px desktop workspace may start with a 232px navigation rail, 24–32px gutters and a main column with a 320px inspector. At tablet width move the inspector to a drawer; at phone width replace the sidebar with accessible navigation.

### Decision and implementation details

Create a grid overlay during QA: annotate left/right edges, headings, repeated baselines and row heights. Compare padding at the same semantic level, not merely equal CSS classes. Use denser rows for frequently scanned data and larger interactive targets where touch matters. A table may use 36–48px row heights on desktop as a starting point; do not force height if content wraps. Keep spatial relationships across breakpoints.

### Common failure and repair

Failure pattern: all content has 24px padding regardless of density, creating excessive vertical scrolling. Repair by introducing compact table/list tokens and spacious section tokens instead of one universal gap.

### Acceptance criteria

Test mixed label lengths and 200% zoom. No accidental whitespace caused by fixed card heights; related edges align within each region.

## 12 — Responsive design as recomposition

Responsiveness is not just shrinking the desktop. Reorder content around the task, while preserving meaning and functionality.

### Implementation procedure

Define a narrow layout first for primary tasks. Use content-driven breakpoints, intrinsic sizing, minmax(0,1fr), wrap and container queries where supported. Collapse noncritical inspector panels into labeled drawers; retain alternate controls for drag interactions. Keep table overflow local. Respect safe-area insets and dynamic viewport behavior.

### Worked example

Desktop calendar: full week with a detail pane. Mobile: agenda list and date picker; editing opens an accessible full-width sheet. Both share event data and editing behavior.

### Decision and implementation details

Create a breakpoint behavior table, not just CSS media query list: what moves, what remains, what collapses, what becomes a sheet, and what changes interaction. Choose breakpoints when content actually collides. Keep primary actions available without relying on hover or desktop drag. Ensure focus is not lost when layout changes; prefer CSS reflow when semantics do not change.

### Common failure and repair

Failure pattern: seven calendar columns shrink to unreadable slivers at 390px. Repair by changing view to day/agenda and preserving date navigation, edit, conflict handling and event detail.

### Acceptance criteria

Test 320, 390, 768, 1024 and 1440 CSS px; test landscape, keyboard, touch, long labels and zoom. Do not hide a required action at small sizes.

## Practical layout checks
- Grayscale squint test: convert a captured screenshot to grayscale or inspect it at small scale. Identify one focal point and intended second/third reading targets. If the primary action disappears, repair size/position/contrast rather than adding another gradient. Without vision, compare semantic order and measured dimensions, not aesthetic claims.
- Use 4px increments as a default, not a law: 4/8 within controls, 12/16 within groups, 24/32 between regions. Density variants are deliberate, not arbitrary padding. Use `minmax(0,1fr)`, `min-width:0`, flexible heights, `overflow-wrap:anywhere` for identifiers. Keep DOM/keyboard order consistent with visual reading order.
- Semantic tokens and shell: see `../../templates/tokens.css` and `../../templates/workspace-shell.css`. Test contrast for both modes and disabled/hover/focus states; distinguish category color from semantic status. A subtle border separates peer groups, elevated surface identifies overlay.
- Recompose 1440→768→390, not just shrink. At 390 use agenda, focused panes and drawer alternatives; do not hide the only path to an essential action.

## Apply and verify
Use [B07](../../recipes/B07.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
