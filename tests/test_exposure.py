import json
from pathlib import Path

from test_agent import Script, agent, calls

from rivet.context import project_messages
from rivet.exposure import Exposure
from rivet.gateway import Reply


async def test_defer_and_load(tmp_path: Path) -> None:
    a = agent(
        tmp_path,
        Script(
            calls(("delete_file", '{"path":"keep"}')),
            calls(("load_tools", "{}")),
            calls(("delete_file", '{"path":"keep"}')),
            Reply("done"),
        ),
    )
    a.state.task = "Explain this repository"
    a.tools.approve = lambda *_: False
    (tmp_path / "keep").write_text("mine")
    assert await a.run() == "done"
    assert (tmp_path / "keep").read_text() == "mine"
    outputs = [
        json.loads(m["content"])["output"]
        for m in a.state.messages
        if m["role"] == "tool"
    ]
    assert "load_tools" in outputs[0] and outputs[-1] == "rejected"
    assert a.state.events[0]["tool_count"] < a.state.events[-1]["tool_count"]


def test_lean_schemas(tmp_path: Path) -> None:
    a = agent(tmp_path, Script())
    tools = a.tools
    selected = Exposure(tools, "Search for handlers", False)
    limited = selected.schemas("", False)
    assert len(json.dumps(limited)) < len(json.dumps(tools.schemas())) * 0.6
    assert all("title" not in t["function"]["parameters"] for t in limited)
    assert (
        "depth"
        in tools.schemas({"list_files"})[0]["function"]["parameters"]["properties"]
    )
    assert not Exposure(tools, "hello", False).schemas("", False)
    assert len(Exposure(tools, "hello", True).schemas("", False)) == len(tools.entries)


def test_projection_keeps_latest_and_transcript() -> None:
    data = json.dumps({"ok": True, "seconds": 3, "output": "π" * 2000})
    messages = [{"role": "assistant", "tool_calls": [{"id": str(i)}]} for i in range(2)]
    for i in (1, 0):
        messages.insert(
            i + 1, {"role": "tool", "tool_call_id": str(i), "content": data}
        )
    sent = project_messages(messages, 256)
    assert "shortened" in sent[1]["content"] and len(sent[1]["content"]) < 300
    assert sent[-1]["content"] == "π" * 2000 and messages[1]["content"] == data
    assert sent[1]["tool_call_id"] == "0" and sent[-1]["tool_call_id"] == "1"


async def test_lookup(tmp_path: Path) -> None:
    (tmp_path / "abc.py").write_text("def calc(): pass")
    script = Script(calls(("search_files", '{"query":"calc"}')), Reply("abc.py:1"))
    a = agent(tmp_path, script)
    a.state.task = "Find the definition of calc"
    assert await a.run() == "abc.py:1"
    assert a.state.events[0]["tool_count"] == 1
    assert a.state.events[-1]["tool_count"] == 0
    assert "abc.py:1" in script.sent[-1][-1]["content"]


async def test_no_fabricated_location(tmp_path: Path) -> None:
    import pytest

    from rivet.gateway import Failure

    (tmp_path / "abc.py").write_text("def calc(): pass")
    a = agent(
        tmp_path,
        Script(calls(("search_files", '{"query":"calc"}')), Reply("abc.py:10")),
    )
    a.state.task = "Find the definition of calc"
    with pytest.raises(Failure, match="cite"):
        await a.run()


async def test_new_turn_resets_loading(tmp_path: Path) -> None:
    from rivet.agent import State
    from rivet.config import load
    from rivet.memory import Store
    from rivet.runtime import Runtime
    from rivet.workspace import Root

    store = Store(tmp_path / ".test.sqlite", Root(tmp_path, load()))
    script = Script(calls(("load_tools", "{}")), Reply("done"), Reply("hello"))
    runtime = Runtime(store, lambda _: script, lambda *_: False, lambda _: None)
    s = State("inspect", "local4")
    await runtime.run(s)
    s.messages.append({"role": "user", "content": "Hello"})
    await runtime.run(s)
    assert s.events[-1]["tool_count"] == 0
    store.db.close()


def test_text_only_summary() -> None:
    from rivet.text_tools import encode

    messages = [
        calls(("list_files", "{}")).message(),
        {"role": "tool", "content": "abc.py", "tool_call_id": "0"},
    ]
    encoded = encode(messages, [])
    assert encoded[0]["role"] == "assistant" and "CALL" in encoded[0]["content"]
    assert encoded[-1]["role"] == "user" and "abc.py" in encoded[-1]["content"]
