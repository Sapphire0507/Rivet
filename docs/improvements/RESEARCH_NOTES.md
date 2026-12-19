# Engineering references

| Public source | Observation | Rivet application and boundary |
| --- | --- | --- |
| [Anthropic long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Progress artifacts reconnect separate sessions. | Save pending work and latest evidence with the SQLite checkpoint. Never assume files survived unchanged. |
| [OpenAI harness engineering](https://openai.com/index/harness-engineering/) | Small entry points lead to deeper repository knowledge. | Load individual tools and instructions as needed. Project prose cannot change permissions. |
| [Codex App Server](https://openai.com/index/unlocking-the-codex-harness/) | A protocol separates a stateful service from clients. | Give observations IDs and versioned messages. A local child process does not provide a multi-client server. |
| [Google ADK workflows](https://google.github.io/adk-docs/agents/workflow-agents/) | Sequential, loop and parallel patterns solve different coordination problems. | Require ownership and cancellation tests before parallel writers. No framework dependency. |
| [Aider repository maps](https://aider.chat/docs/repomap.html) | Dependencies help rank symbols within a token budget. | Extract Python definitions and imports on demand. Static names miss dynamic imports. |
| [SWE-agent](https://arxiv.org/abs/2405.15793) | Tool interfaces affect model behavior. | Give precise file diagnostics and grouped actions. Coding results do not generalize to every agent. |
| [ReAct](https://arxiv.org/abs/2210.03629) | Observations can change the next action. | Feed execution errors into recovery without storing private reasoning traces. |
| [Reflexion](https://arxiv.org/abs/2303.11366) | Feedback from prior attempts informs retries. | Retain the failure category and next step. Feedback is evidence of an attempt, never proof of success. |
| [Harness-Bench](https://arxiv.org/abs/2605.27922) | Shared environments and budgets distinguish configuration effects across models. | Pair identical tasks with switches on and off, record calls, outcome and latency separately. Scripted responses test mechanics only. |
