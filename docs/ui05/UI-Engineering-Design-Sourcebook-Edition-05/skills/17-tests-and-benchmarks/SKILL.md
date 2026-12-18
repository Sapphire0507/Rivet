---
name: 17-tests-and-benchmarks
description: Use to compare implementations and establish release evidence.
---
# Tests and benchmarks

Load to compare implementations and establish release evidence. Start with the closest existing screen and its current behavior.

## Field exercise
Freeze fixture, browser build, fonts, clock, timezone and budget. Blind the submissions. Execute the same recovery path twice and inspect changed pixels before approving a baseline. A faster agent that loses an edit fails the gate regardless of visual score.

## 28 — Testing, evaluation and benchmark

Quality gates are more useful than subjective praise. Separate functional correctness, visual judgment and measurable performance.

### Implementation procedure

Run project build, lint, typecheck and unit tests. Use browser E2E for key workflows, accessibility scans and manual checks. Score visual design on hierarchy, typography, spacing, consistency, originality and responsiveness using evidence. Compare against chosen direction; evaluate new work and regression. Do not lower gates to declare success.

### Worked example

For LifeOS test creating a task, starting a timer, persisting a session, moving an event, completing a dependency and exporting/restoring. Score UI independently from pass/fail data tests.

### Decision and implementation details

Use the single release gate and weighted quality rubric below; compare agents using the same prompt, resources, device and fixture. Record intervention count, results and limitations. A high aesthetic score cannot offset a blocker.

### Common failure and repair

Failure pattern: model claims 100% done but only static dashboard is visible. Repair by testing each core action, reload/persistence, error state and mobile flow; grade missing/unverified items accordingly.

### Acceptance criteria

P0 broken task, data loss, safety or unauthorized access blocks release. P1 significant access or navigation issue also blocks readiness. Unverified license blocks reuse. Do not invent measurements.

## Agent workflow and handoff (former chapter 30)

Make the design process executable by an autonomous coding agent. Do not bury mandatory instructions in a catalogue. Set a bounded implementation loop: read, design, build, run, inspect, correct, verify. For a complex task, establish a working vertical slice and a definition of done for each route. Maintain small checkpoints and do not hide gaps under placeholders. If visual browsing is unavailable, use the manual's original sketches, document the missing capability and run feasible programmatic checks.

Failure pattern: agent spends its effort writing an elaborate plan and never implements, or ships everything at once without testing. Repair with executable milestones and a final evidence table that clearly names unverified work.

### Acceptance criteria
Completion requires real flows and evidence, not just a generated scaffold. If tools are missing, mark checks NOT RUN and describe how the user can verify.

## Apply and verify
Use [B20](../../recipes/B20.md) as a worked screen and [Benchmark protocol](../../benchmarks/README.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
