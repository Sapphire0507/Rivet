"""Bounded read-only fan-out. The parent keeps its exclusive workspace lease."""

import asyncio
from typing import TYPE_CHECKING, Literal

from pydantic import Field

from .agent import Agent, State
from .config import Strict
from .control import envelope
from .gateway import Data, Failure
from .tools import Registry
from .workspace import Denied

if TYPE_CHECKING:
    from .runtime import Runtime


class Assignment(Strict):
    role: Literal["reviewer", "planner", "researcher", "debugger"]
    task: str = Field(max_length=1000)
    artifacts: list[str] = Field(default_factory=list, max_length=8)


class Fanout(Strict):
    jobs: list[Assignment] = Field(min_length=2, max_length=4)


def install(runtime: "Runtime", parent: State, reg: Registry) -> None:
    async def review(jobs: list[Data]) -> list[Data]:
        limits = reg.root.cfg.agent
        n = len(jobs)
        rounds = min(6, (limits.iterations - parent.iterations - 1) // n)
        calls = min(8, (limits.calls - parent.calls) // n)
        if min(rounds, calls) < 1:
            raise Denied("Insufficient shared agent budget")
        pool = asyncio.Semaphore(limits.workers)
        for job in jobs:
            for path in job["artifacts"]:
                reg.root.parts(path)

        async def worker(job: Data) -> Data:
            async with pool:
                role = job["role"]
                child = State(
                    job["task"]
                    + "\nRead-only review. Report evidence or blockers. Assigned paths: "
                    + str(job["artifacts"]),
                    parent.model,
                )
                child.coordinator = parent.id
                tools = Registry(reg.root, lambda *_: False)
                tools.entries = {
                    k: v for k, v in tools.entries.items() if v[1] == "read"
                }

                def report(data: Data) -> None:
                    runtime.report(
                        dict(data, root_agent=parent.id, agent_id=child.id, role=role)
                    )

                def lifecycle(status: str) -> None:
                    event = dict(
                        envelope(parent.id, parent.work, "coordinator"),
                        child=child.id,
                        specialist=role,
                        lifecycle=status,
                    )
                    parent.events.append(event)
                    runtime.report(event)
                    runtime.store.save(parent)

                lifecycle("started")
                try:
                    agent = Agent(
                        child,
                        runtime.provider(child.model),
                        tools,
                        runtime.store.save,
                        report,
                        role,
                    )
                    agent.cfg = agent.cfg.model_copy(
                        update={
                            "agent": limits.model_copy(
                                update={"iterations": rounds, "calls": calls}
                            )
                        }
                    )
                    answer = await agent.run()
                    return dict(
                        id=child.id,
                        role=role,
                        status=child.status,
                        unverified_answer=answer[:2000],
                    )
                except (Failure, ValueError, OSError) as exc:
                    child.status = "failed"
                    return dict(id=child.id, role=role, blocker=str(exc)[:250])
                except asyncio.CancelledError:
                    child.status = "cancelled"
                    raise
                finally:
                    parent.calls += child.calls
                    parent.iterations += child.iterations
                    runtime.store.save(child)
                    lifecycle(child.status)

        tasks = [asyncio.create_task(worker(job)) for job in jobs]
        try:
            return list(await asyncio.gather(*tasks))
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

    reg.add(
        "parallel_review",
        "Assign 2–4 concurrent read-only specialists. Synthesize their unverified findings.",
        "read",
        Fanout,
        review,
    )
