from collections.abc import Callable
from pathlib import Path

import pytest

from rivet.agent import Agent, State
from rivet.config import load
from rivet.gateway import Data, Failure, Reply
from rivet.tools import Registry
from rivet.workspace import Root


class Script:
    def __init__(self, *replies: Reply | Failure):
        self.queue = list(replies)
        self.sent: list[list[Data]] = []

    async def chat(
        self,
        messages: list[Data],
        tools: list[Data],
        emit: Callable[[str], None] | None = None,
    ) -> Reply:
        self.sent.append(messages)
        r = self.queue.pop(0)
        if isinstance(r, Failure):
            raise r
        return r


def calls(*pairs: tuple[str, str]) -> Reply:
    return Reply(
        calls=[
            {"id": str(i), "type": "function", "function": {"name": n, "arguments": a}}
            for i, (n, a) in enumerate(pairs)
        ]
    )


def agent(path: Path, script: Script) -> Agent:
    return Agent(
        State("inspect", "local4"),
        script,
        Registry(Root(path, load()), lambda *_: True),
        lambda _: None,
        lambda _: None,
    )


async def test_loop(tmp_path: Path) -> None:
    script = Script(
        calls(("unknown", "{}"), ("read_file", "{")),
        calls(("list_files", "{}")),
        Reply("done"),
    )
    a = agent(tmp_path, script)
    assert await a.run() == "done"
    assert [m["tool_call_id"] for m in script.sent[1][-2:]] == ["0", "1"]
    assert a.state.calls == 3 and a.state.status == "answered"
    assert a.state.events[1]["ok"] is False


async def test_bounds(tmp_path: Path) -> None:
    for response in [Failure("connection"), calls(("list_files", "{}"))]:
        a = agent(tmp_path, Script(response))
        a.cfg.agent.iterations = 1
        with pytest.raises(Failure):
            await a.run()
        assert a.state.status == "failed"


REQUEST = "List the files in this project and briefly explain its purpose."


async def test_overview_requires_evidence(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("A compiler")
    script = Script(
        Reply("empty plan"),
        calls(("list_files", "{}")),
        calls(("read_file", '{"path":"README.md"}')),
        Reply("README.md describes a compiler"),
    )
    a = agent(tmp_path, script)
    a.state.task = REQUEST
    assert await a.run() == "README.md describes a compiler"
    assert script.sent[0][1]["content"] == REQUEST
    assert "A compiler" in script.sent[-1][-1]["content"]
    assert a.state.calls == 2


async def test_no_unverified_overview(tmp_path: Path) -> None:
    (tmp_path / "file").write_text("Hello")
    a = agent(
        tmp_path,
        Script(
            calls(("list_files", "{}")),
            calls(("read_file", '{"path":"missing"}')),
            Reply("guess"),
            Reply("another guess"),
        ),
    )
    a.state.messages.append({"role": "user", "content": REQUEST})
    with pytest.raises(Failure, match="read_file"):
        await a.run()
    assert a.state.status == "failed"
    assert all("guess" not in str(m) for m in a.state.messages)


async def test_simple_chat(tmp_path: Path) -> None:
    a = agent(tmp_path, Script(Reply("hello")))
    a.state.task = "hello"
    assert await a.run() == "hello"
    assert a.state.calls == 0


async def test_taskforge_unsupported_claim(tmp_path: Path) -> None:
    claim = Reply("Successfully implemented and tested the app.")
    script = Script(claim, claim)
    a = agent(tmp_path, script)
    a.state.task = "Build a fully functional command-line task management application in taskforge/. Run the entire test suite."
    a.state.changed = ["previous.py"]
    result = await a.run()
    assert "Task incomplete" in result and "Successfully" not in str(a.state.messages)
    assert len(script.sent) == 2 and a.state.status == "unverified"


async def test_plan_does_not_prove_implementation(tmp_path: Path) -> None:
    claim = Reply("Done")
    a = agent(tmp_path, Script(calls(("update_plan", '{"steps":[]}')), claim, claim))
    a.state.model = "smoke"
    a.state.task = "Build an application. Create a plan before implementation."
    assert "No successful file" in await a.run()
    assert a.state.calls == 1 and a.state.status == "unverified"


async def test_implementation_requires_requested_verification(tmp_path: Path) -> None:
    claim = Reply("All tests passed")
    a = agent(
        tmp_path,
        Script(
            calls(
                (
                    "plan_implementation",
                    '{"approach":"Make the app","files":[{"path":"app.py","action":"Implement app"}]}',
                )
            ),
            calls(("write_file", '{"path":"app.py","content":"pass"}')),
            claim,
            claim,
        ),
    )
    a.state.task = "Build an application. Run the entire test suite."
    assert "No current verification" in await a.run()
    assert a.state.status == "unverified"


async def test_plan_checklist_work_order(tmp_path: Path) -> None:
    from rivet.memory import Store

    start = calls(
        (
            "plan_implementation",
            '{"approach":"Separate logic and docs","files":[{"path":"a.py","action":"Implement"},{"path":"README.md","action":"Document"}]}',
        )
    )
    script = Script(
        start,
        calls(("write_file", '{"path":"a.py","content":"pass"}')),
        calls(("write_file", '{"path":"README.md","content":"Usage"}')),
        Reply("done"),
    )
    a = agent(tmp_path, script)
    a.cfg.agent.auto_batch = False
    a.state.task = "Build a Python application with a README."
    a.state.model = "smoke"
    store = Store(tmp_path / ".state.sqlite", a.tools.root)
    a.save = store.save
    events: list[Data] = []
    a.report = events.append
    assert await a.run() == "done"
    assert (
        next(i for i, e in enumerate(events) if "approach" in e)
        < next(i for i, e in enumerate(events) if "todos" in e)
        < next(i for i, e in enumerate(events) if e.get("request") == "write_file")
    )
    assert [[t["status"] for t in e["todos"]] for e in events if "todos" in e] == [
        ["active", "pending"],
        ["done", "active"],
        ["done", "done"],
    ]
    assert store.get(a.state.id).todos == a.state.todos
    store.db.close()
