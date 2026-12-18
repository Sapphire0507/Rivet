---
name: 08-state-forms-and-data
description: Use to connect real requests, forms or charts.
---
# State forms and data

Load to connect real requests, forms or charts. Start with the closest existing screen and its current behavior.

## Field exercise
Simulate an older filter request resolving last. Bind both totals and rows to one query key, keep the previous range visibly labeled until replacement, and ignore superseded completions. Invalid input returns a field message with the original draft intact.

## 13 — State design and genuine data

A UI is a state machine. Visual completeness requires more than a happy-path screenshot.

### Implementation procedure

List each domain state and each asynchronous state separately. Use stable identifiers, deterministic formatting, clear loading and retry behavior, optimistic updates only where reversible, and visible pending states. Keep animation derived from actual state. Handle empty, partial, stale, unauthorized, offline, conflict and failure states.

### Worked example

A calendar save can be editing, validating, saving, saved or failed. On failure keep the form and show retry; do not animate the event into the schedule as if persistence succeeded.

### Decision and implementation details

Define status transitions in domain terms. Example: planned → active → paused → completed or canceled; failed persistence remains pending/failed, not completed. Distinguish initial fetch from background refresh, empty dataset from no search results, and local draft from server-accepted record. Derive UI metrics from records and keep fixtures deterministic. Avoid storing animation state as business truth.

### Common failure and repair

Failure pattern: every action is optimistic even when irreversible. Repair by choosing confirmation for destructive or financial actions, optimistic state only for reversible low-risk updates, rollback and clear error recovery.

### Acceptance criteria

Refresh after each change and inspect persisted state. Simulate a rejected request and a slow response. Check double click, cancellation and repeated navigation.

## 14 — Navigation and information architecture

Navigation expresses a product's mental model. Make orientation and recovery predictable.

### Implementation procedure

Group destinations by user goals; use consistent route names, active state and context. Add breadcrumbs for nested entities when helpful. Use a command palette for shortcuts, not the only path. Preserve URL state for shareable filters and deep links where appropriate. Define back and Escape behavior.

### Worked example

LifeOS separates Today, Schedule, Academics, Projects, Fitness and Review. A course detail keeps a clear return path. A quick-add command works across routes but has a visible button equivalent.

### Decision and implementation details

A route map should reveal the application's mental model. Separate destinations (Today, Projects) from actions (Add task, Start session). Use persistent navigation for high-frequency areas and contextual actions for the selected item. Deep links should preserve the selected entity, while back navigation returns to the original state where practical. Use a command palette as an accelerator, not a hidden feature inventory.

### Common failure and repair

Failure pattern: hamburger menu contains settings, current task and every possible action. Repair by grouping navigation and placing task-specific actions near content; use shortcuts and search as optional access paths.

### Acceptance criteria

Test keyboard-only journey, direct URL reload, history, focus restoration and narrow screen navigation. No unexplained icon-only destinations.

## 21 — Data visualization and information design

A chart must answer a question, not merely decorate a dashboard.

### Implementation procedure

Choose bar for comparisons, line for ordered trends, scatter for relationship, distribution plots for spread and tables for exact values. Label units and time range, handle missing data explicitly, use meaningful baselines, preserve category colors and accessible summaries. Avoid gratuitous 3D charts and dual axes unless justified.

### Worked example

Study time by subject: horizontal bars with target markers and a text summary. Weekly trends: line with dates and tooltip. No pie chart of unrelated metrics such as weight, grades and commits.

### Decision and implementation details

For each metric define numerator, denominator, unit, window and data source. Show current vs target only when target is meaningful; annotate missing periods rather than joining through them silently. Avoid misleading pie charts for non-parts-of-whole data. Provide direct labels or accessible details for exact values. Choose chart scales based on the decision; bars usually start at zero.

### Common failure and repair

Failure pattern: chart axes disappear and a steep trend is created from narrow scales. Repair with labeled axis, clear range, truthful comparison and a plain-language summary. Do not animate from invented prior values.

### Acceptance criteria

Verify with zero, missing, negative, huge and sparse datasets; test keyboard, resize and color-blindness. Ensure values match the underlying data and avoid implying causation.

## 22 — Forms, validation and onboarding

A form is a conversation about information; prioritize recovery over ornament.

### Implementation procedure

Ask only necessary fields; group logically, label inputs and describe constraints upfront. Use appropriate input types, autocomplete and validation timing. Keep user data on failure. Distinguish required and optional. For steps, show progress honestly and allow back navigation without loss.

### Worked example

A project creation flow asks name and category first, allows optional deadline later, and uses a meaningful date picker. It should not force filling 12 irrelevant fields before saving.

### Decision and implementation details

Treat form flow as a state graph: pristine, dirty, valid, invalid, submitting, succeeded, failed. Use blur validation for field constraints when useful and submit validation for complete record checks; avoid yelling errors during every keystroke. Preserve draft on recoverable errors. For date/time fields show locale and time zone if relevant. For destructive reset require deliberate confirmation.

### Common failure and repair

Failure pattern: button goes disabled without telling user which fields are invalid. Repair with descriptive field error, error summary if needed, valid/invalid state, and visible retry when saving fails.

### Acceptance criteria

Test invalid, empty, duplicate and long inputs; keyboard, mobile input, asynchronous validation, refresh and double-submit. Focus errors or summarize them when appropriate.

## UI state machine pattern
```ts
type Resource<T> =
  | { tag: 'loading' }
  | { tag: 'empty' }
  | { tag: 'ready'; data: T; stale: boolean }
  | { tag: 'error'; message: string; previous?: T }
  | { tag: 'offline'; cached?: T }
  | { tag: 'forbidden' };
type Mutation<T> =
  | { tag: 'idle' }
  | { tag: 'submitting'; draft: T; requestId: string }
  | { tag: 'failed'; draft: T; message: string }
  | { tag: 'succeeded'; value: T };
```
Represent domain states independently. Validate and apply transitions in domain functions; use request IDs/abort to reject stale responses. Do not represent empty search as empty database, pending as zero, or unauthorized as hidden UI only. Preserve drafts and selection on error; retry safely. Derive statistics from authoritative records. Test duplicate submissions, stale updates, offline writes, permission changes and migration failures. Use accessible pending/error announcements without repeatedly announcing each event.

## Apply and verify
Use [B06](../../recipes/B06.md) as a worked screen and [State fixture](../../examples/queue.html) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
