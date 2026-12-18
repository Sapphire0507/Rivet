---
name: 06-react-architecture
description: Use to split routes, loading boundaries and client behavior.
---
# React architecture

Load to split routes, loading boundaries and client behavior. Start with the closest existing screen and its current behavior.

## Field exercise
Let the URL own the selected conversation. Fetch authorized summaries on the server, pass a serializable initial value, then mount a client composer keyed by thread. Cache drafts by user and thread outside a remounting subtree. Test a slow reply arriving after navigation.

## 25 — Frontend architecture and resilience

A beautiful application must keep working when data, devices or dependencies change.

### Implementation procedure

Separate domain models, storage/API adapters, feature state and components. Use a single source of truth; derive metrics rather than storing redundant copies. Validate external input and persist schema versions. Use error boundaries for unexpected render failures and explicit errors for expected operations. Do not expose secrets in frontend bundles.

### Worked example

A local-first planner uses an IndexedDB repository, typed domain services and a calendar view that consumes derived occurrences. Import validates data before committing; backup restores through a transaction.

### Decision and implementation details

Model data as records with stable IDs and explicit status. Keep persisted domain state separate from transient UI state (open sheet, selected tab). Use an adapter interface for local storage or API; validate imports, handle migration and transaction boundaries. Keep analytics derived and test time calculations independently. Never persist credentials or unrelated personal data merely for demo realism.

### Common failure and repair

Failure pattern: data is hardcoded into the dashboard, while project editor writes separate localStorage state. Repair with a shared domain repository and selectors so changes propagate to every route.

### Acceptance criteria

Test reload, schema migration, corrupt import, quota error and failed network. No fake local persistence or hardcoded values in production view.

## Apply and verify
Use [B09](../../recipes/B09.md) as a worked screen and [Route boundary](../../templates/route.tsx) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.
