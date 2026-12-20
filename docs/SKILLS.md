# Rivet skills

Rivet picks up to three built-in skills per step. The CLI and Desktop share a router, a tool registry and workspace preferences. No separate routing model or network request is needed. A short question can use zero skills.

Open **Skills** in Desktop or search for it with Ctrl+K. Search by trigger, select a skill, then use the switch to change guidance for future tasks in the current workspace. Switches affect optional instructions and optimizations. They cannot disable approval policy, scope checks, required planning, argument validation or verification requirements.

| Stage | Built-in skills | Behavior |
| --- | --- | --- |
| Design | implementation-plan, todo, explore | Plan complex builds, work through the checklist or gather evidence. |
| Build | create-file, batch-create, python, unit-tests | Focus on a file or a batch, match the requested API and exercise real code. The local batch grammar limits paths and file count. |
| Recover | syntax-repair, debug, truncation-recovery | Prioritize the previous failure on the next attempt, within the configured repair budget. |
| Validate | verification, completion-review | Propose checks and distinguish test evidence from a write receipt. |

## Add a reference

Choose **Import skill**, give it a lowercase name such as `review-style`, and select a Markdown file up to 8 KiB. Start a CLI or Desktop request with `@review-style Review the changes in src/main.py`. Only one imported skill can be requested per turn. Rivet uses the first 1,200 characters as untrusted user context. Put the most useful guidance first. Do not include credentials or private information that should stay off the selected model's endpoint.

Imported references and switches live in the session database under the workspace path. The importer does not install scripts or add tools. Existing repository files at `skills/<name>/SKILL.md` remain separate and available through the workspace discovery tools. The Skills page manages built-ins and database imports.

## Read the evidence

Expand model steps in Workbench → Activity to see routed skills. The Skills page summarizes the latest 50 saved sessions in this workspace. Steps count iteration events, including automatic actions. Tokens count reported totals. A tool failure can be followed by a successful recovery. One step can use multiple skills and each receives the same step totals, so use Usage for overall consumption. Counts do not establish which skill caused a success or failure.
