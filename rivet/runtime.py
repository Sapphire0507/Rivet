import asyncio
from collections.abc import Callable
from typing import Literal

from .agent import Agent, State
from .config import Strict
from .gateway import Data, Failure, Provider
from .memory import Store
from .project import install
from .tools import Approval, Registry


class Delegation(Strict):
    role: Literal["planner", "coder", "reviewer", "tester", "debugger"]
    task: str


class Retrieval(Strict):
    query: str


class Runtime:
    def __init__(
        self,
        store: Store,
        provider: Callable[[str], Provider],
        approve: Approval,
        report: Callable[[Data], None],
        stream: Callable[[str], None] | None = None,
    ):
        self.store = store
        self.provider = provider
        self.approve = approve
        self.report = report
        self.stream = stream
        self.lock = asyncio.Lock()

    async def run(self, state: State) -> str:
        async with self.lock:
            return await self._run(state, "coder", 0, state)

    async def _run(self, s: State, role: str, depth: int, parent: State) -> str:
        root = self.store.root
        cfg = root.cfg
        reg = Registry(root, self.approve, self.stream)
        install(reg)
        reg.add(
            "retrieve",
            "Rank relevant file paths by indexed words",
            "read",
            Retrieval,
            self.store.retrieve,
        )

        async def delegate(role: str, task: str) -> Data:
            alias = cfg.routing.get(role, s.model)
            if alias != s.model and (
                cfg.security.network == "deny"
                or not self.approve(
                    "network",
                    "switch_profile",
                    {"model": alias, "provider": cfg.models[alias].provider},
                )
            ):
                return {"error": "profile change rejected"}
            child = State(task, alias)
            child.plan = s.plan.copy()
            child.checks = s.checks
            child.check_start = len(s.checks)
            child.changed = s.changed.copy()
            child.iterations = s.iterations
            child.calls = s.calls
            try:
                answer = await self._run(child, role, depth + 1, parent)
                return {
                    "id": child.id,
                    "status": child.status,
                    "answer": answer,
                    "changes": child.changed,
                }
            except Failure as e:
                return {"error": str(e)}
            finally:
                s.iterations = child.iterations
                s.calls = child.calls
                reg.changed.update(child.changed)
                reg.seen.clear()

        if depth < cfg.agent.depth:
            reg.add(
                "delegate",
                "Assign a bounded subtask to a specialist",
                "read",
                Delegation,
                delegate,
            )
        self.report({"session": s.id, "role": role, "model": s.model, "depth": depth})
        agent = Agent(
            s, self.provider(s.model), reg, self.store.save, self.report, role
        )
        return await agent.run()
