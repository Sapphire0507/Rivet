---
name: 01-discovery-and-contracts
description: Use to scope a route or resolve vague product goals.
---
# Discovery and contracts

Load to scope a route or resolve vague product goals. Start with the closest existing screen and its current behavior.

## Field exercise
Write a falsifiable five-second question before sketching. For a review queue ask which submission needs intervention. Run it with one item and 500 items. If urgency disappears when sorted by date, make the unresolved exception a separate region.

## 01 — The design contract

A product is not a pile of attractive components. Define the job, audience, constraints and success conditions before selecting an effect. Separate aesthetic ambition from task completion.

### Implementation procedure

Write a one-sentence job-to-be-done for each primary route. Identify the action that must be obvious in five seconds; specify one primary and at most two supporting actions. Record the real data shapes, permissions, device constraints and failure modes. Establish whether the task is product software, editorial content, commerce or a campaign.

### Worked example

For a study planner the primary job is choosing the next action, not viewing a wall of analytics. The first view gives the next session, a start button and upcoming obligations; the weekly report is a separate view.

### Decision and implementation details

Translate abstract adjectives into checks. “Premium” is not a requirement until it becomes specific: precise baseline alignment, calm surfaces, intentional type contrast, and no uncontrolled visual noise. For each route write a primary decision and a counterexample. If a page has several equally important jobs, split the screen by sequence or give the user a mode switch. Make the most frequent action shortest, not the rarest action most beautiful.

### Common failure and repair

Failure pattern: a dashboard shows totals, trends, recent activity and a greeting before revealing the user's next action. Repair by moving that action first, making secondary evidence compact, and removing the generic greeting if it has no function.

### Acceptance criteria

Reject a design that could be rebranded into an unrelated product simply by changing its logo. Ask a reviewer to name the page's purpose and primary action from a screenshot, without narration.

## 02 — Research before building

Research is the source of design judgment, not a license to clone. Build a small evidence board around comparable user journeys.

### Implementation procedure

Find three references for the same user job and two contrasting references for visual language. Capture only lawful public examples; record source, date, viewport and observed behavior. Annotate hierarchy, proportion, navigation, interaction and failure states. Separate reusable principles from distinctive proprietary art. If browsing is blocked use accessible public design-system guidance and disclose the gap.

### Worked example

For an analytics workspace compare a dense table-based product, a quieter chart-first product and an accessible filter pattern. Extract the toolbar placement and comparison logic, not brand graphics.

### Decision and implementation details

Collect reference evidence in a matrix with columns: screenshot or URL, user task, dominant region, reading order, density, component behavior, responsive strategy and transferable principle. Observe one reference in motion if accessible; static screenshots cannot demonstrate focus, cancellation or latency. Record at least one bad reference and explain why it fails. In a design report, distinguish observed facts from proposed design choices.

### Common failure and repair

Failure pattern: the agent copies a competitor's palette, hero and card layout without understanding the workflow. Repair by extracting structure and interaction principles only; generate a new composition with original copy, identity and data.

### Acceptance criteria

Each reference must lead to a decision with a reason. Do not cite a homepage as evidence of a private logged-in screen. Do not reproduce exact trade dress or paid screenshots.

## Tier-aware contract
For Tier 1, inspect the affected code and fix the problem; no new Markdown. For Tier 2, write these ten lines inline in the final report, with actual values (not a separate file):
1. Job / audience:
2. Primary action:
3. Supporting actions:
4. Information hierarchy / reading order:
5. Data source and unknowns:
6. Domain / async states:
7. Responsive recomposition:
8. Visual language / tokens:
9. Accessibility and performance constraints:
10. Acceptance checks and evidence:

For Tier 3, expand these into DESIGN.md plus route/state matrix, tokens and evidence links; use one document, not a separate research file per chapter. Select a vertical slice. For design references use public sources with observable behavior; if tools are unavailable, distinguish proposed direction from observation. For LifeOS-like apps: now-line, time stamps, one action accent, current task first; use a dense console only in planning. No ambient WebGL.

Useful public research entry points (inspiration, not reuse grants): [Siteinspire](https://www.siteinspire.com/), [Mobbin](https://mobbin.com/), [NN/g visual hierarchy](https://www.nngroup.com/articles/visual-design-principles/). Do not bypass access limits.

## Apply and verify
Use [B01](../../recipes/B01.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
