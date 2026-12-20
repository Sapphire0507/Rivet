import asyncio
import fcntl
from collections.abc import Callable
from typing import Literal

from pydantic import Field

from . import knowledge, mcp, scheduler
from .agent import Agent, State
from .config import Strict
from .control import Decision, Finding, record_decision, record_hypothesis
from .gateway import Data, Failure, Provider
from .memory import Store
from .project import install
from .tools import Approval, Registry


class Delegation(Strict):
    role: Literal["planner", "coder", "reviewer", "tester", "debugger"]
    task: str


class Note(Strict):
    kind: Literal["project", "semantic", "episodic", "procedural"]
    body: str = Field(max_length=1200)

    confidence: float = Field(default=0.5, ge=0, le=1)
    days: int = Field(default=0, ge=0, le=3650)


class Revision(Strict):
    note: int
    revision: int
    body: str = Field(max_length=1200)
    valid: bool = True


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
        if state.coordinator:
            raise Failure(
                "Read-only review finished. Continue in the coordinator session."
            )
        async with self.lock:
            with self.store.root.directory() as fd:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise Failure(
                        "Workspace already running another Rivet task"
                    ) from None
                try:
                    return await self._run(state, "coder", 0, state)
                finally:
                    fcntl.flock(fd, fcntl.LOCK_UN)

    def registry(self, s: State, depth: int, parent: State) -> Registry:
        root = self.store.root
        cfg = root.cfg

        def consent(level: str, name: str, args: Data) -> bool:
            allowed = self.approve(level, name, args)
            s.work.decision = "allowed" if allowed else "denied"
            return allowed

        reg = Registry(root, consent, self.stream)
        from .journal import Journal
        from .skills import Library

        reg.journal = Journal(self.store, s.id)
        reg.library = Library(self.store)
        install(reg)
        knowledge.install(reg)
        reg.add(
            "record_hypothesis",
            "Track a possible cause and next check. Cite operation numbers.",
            "read",
            Finding,
            lambda **kw: record_hypothesis(s, **kw),
        )
        reg.add(
            "record_decision",
            "Record a proposal or assumption with observed operation numbers.",
            "read",
            Decision,
            lambda **kw: record_decision(s, **kw),
        )
        reg.add(
            "save_memory",
            "Save an unverified workspace note. Never store credentials.",
            "memory",
            Note,
            lambda kind, body, confidence, days: self.store.remember(
                kind, body, "agent:" + s.id, confidence, days
            ),
        )
        reg.add(
            "search_memory",
            "Search unverified workspace notes",
            "read",
            Retrieval,
            self.store.notes,
        )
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

        reg.add(
            "revise_memory",
            "Correct or invalidate a note using its current revision",
            "memory",
            Revision,
            lambda **kw: self.store.revise(source="agent:" + s.id, **kw),
        )
        mcp.install(reg)
        if depth < cfg.agent.depth:
            scheduler.install(self, s, reg)
            reg.add(
                "delegate",
                "Assign a bounded subtask to a specialist",
                "read",
                Delegation,
                delegate,
            )
        return reg

    async def _run(self, s: State, role: str, depth: int, parent: State) -> str:
        reg = self.registry(s, depth, parent)
        self.report(
            {
                "session": s.id,
                "role": role,
                "model": s.model,
                "depth": depth,
                "root_agent": parent.id,
            }
        )
        agent = Agent(
            s, self.provider(s.model), reg, self.store.save, self.report, role
        )
        experience = self.store.experience(s.model)
        if experience["prefer_single"]:
            agent.batch_cap = 2
            agent.event(adaptation="limit automatic batches to pairs", **experience)
        return await agent.run()
