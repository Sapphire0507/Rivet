import json
from pathlib import Path

import httpx
import pytest
from test_agent import Script, agent, calls

from rivet.context import project_messages
from rivet.exposure import Exposure
from rivet.gateway import Reply
from rivet.planning import checklist, observe
from rivet.web_search import web_search


async def test_batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tools = agent(tmp_path, Script()).tools
    for path in ("a", "b"):
        (tmp_path / path).write_text("one")
        tools.read(path)
    approvals = []
    tools.approve = lambda *args: not approvals.append(args)
    raw = json.dumps(dict(edits=[dict(path=p, old="one", new="two") for p in "ab"]))
    result = await tools.dispatch(
        "batch_edit", raw.replace('"old": "one"', '"old": "bad"', 1)
    )
    assert not result["ok"] and tools.root.read("a") == "one"
    (tmp_path / "b").write_text("manual")
    assert not (await tools.dispatch("batch_edit", raw))["ok"]
    assert tools.root.read("a") == "one"
    (tmp_path / "b").write_text("one")
    save = tools.root.write

    def blocked(path, content, expected):
        if path == "b":
            raise OSError("locked")
        return save(path, content, expected)

    monkeypatch.setattr(tools.root, "write", blocked)
    assert not (await tools.dispatch("batch_edit", raw))["ok"]
    assert tools.root.read("a") == "one" and not tools.changed
    monkeypatch.setattr(tools.root, "write", save)
    approvals.clear()
    result = await tools.dispatch("batch_edit", raw)
    assert result["ok"] and len(approvals) == 1
    assert tools.changed == {"a", "b"} and all(
        tools.root.read(p) == "two" for p in "ab"
    )
    todos = checklist([dict(path=p, action="edit") for p in "ab"], True)
    assert observe(todos, "batch_edit", raw, result)
    assert [t["status"] for t in todos] == ["done", "done", "active"]


async def test_web(tmp_path: Path) -> None:
    html = '<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org">A <b>test</b></a><a class="result__snippet">found</a><a class="result__a" href="javascript:bad">bad</a>'

    def route(req):
        assert req.url.host == "html.duckduckgo.com"
        return httpx.Response(200, text=html)

    data = await web_search("test", 4, transport=httpx.MockTransport(route))
    assert json.loads(data)["untrusted_results"] == [
        dict(title="A test", url="https://example.org", snippet="found")
    ]
    a = agent(
        tmp_path, Script(calls(("web_search", '{"query":"test"}')), Reply("A test"))
    )
    a.state.task = "Search the web for test"
    a.tools.approve = lambda *_: True

    async def mocked(**kwargs):
        return data

    a.tools.entries["web_search"] = (*a.tools.entries["web_search"][:3], mocked)
    assert await a.run() == "A test"
    assert [e["tool_count"] for e in a.state.events if "tool_count" in e] == [1, 0]
    a.cfg.security.network = "deny"
    assert (await a.tools.dispatch("web_search", '{"query":"test"}'))[
        "output"
    ] == "rejected"


def test_local_projection(tmp_path: Path) -> None:
    data = json.dumps(
        {
            "ok": True,
            "output": "x\n" * 1500 + "def important_target(): pass\n" + "z\n" * 1500,
        }
    )
    history = []
    for i in range(5):
        history.extend(
            [
                dict(role="assistant", tool_calls=[dict(id=str(i))]),
                dict(role="tool", content=data, tool_call_id=str(i)),
            ]
        )
    projected = project_messages(history, 2048, 4096, "Find important_target")
    assert (
        len(projected[1]["content"]) < 650
        and "important_target" in projected[1]["content"]
    )
    assert history[1]["content"] == data
    reg = agent(tmp_path, Script()).tools
    assert "batch_edit" in Exposure(reg, "Refactor across files", False).names


async def test_batch_write_mixed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tools = agent(tmp_path, Script()).tools
    approvals = []
    tools.approve = lambda *args: not approvals.append(args)
    path = tmp_path / "existing"
    path.write_text("old")
    raw = json.dumps(
        {
            "files": [
                {"path": "dir/new", "content": "new"},
                {"path": "existing", "content": "updated"},
                {"path": "third", "content": ""},
            ]
        }
    )

    async def call():
        return await tools.dispatch("batch_write", raw)

    assert not (await call())["ok"] and not (tmp_path / "dir").exists()
    tools.read("existing")
    path.write_text("external")
    assert not (await call())["ok"] and path.read_text() == "external"
    tools.read("existing")
    save = tools.root.write

    def fail(name, content, expected):
        if name == "third":
            raise OSError()
        return save(name, content, expected)

    monkeypatch.setattr(tools.root, "write", fail)
    assert not (await call())["ok"]
    assert (
        path.read_text() == "external"
        and not (tmp_path / "dir/new").exists()
        and not tools.changed
    )
    monkeypatch.setattr(tools.root, "write", save)
    tools.approve = lambda *_: False
    assert (await call())["output"] == "rejected" and not (
        tmp_path / "dir/new"
    ).exists()
    approvals.clear()
    tools.approve = lambda *args: not approvals.append(args)
    tools.checks.append({"status": 0})
    assert (await call())["ok"] and len(approvals) == 1
    assert path.read_text() == "updated" and (tmp_path / "dir/new").read_text() == "new"
    assert (
        tools.changed == {"existing", "dir/new", "third"} and tools.checks[-1]["stale"]
    )


@pytest.mark.parametrize("other", ["a", "a/b", "../outside", ".env"])
async def test_batch_write_conflicts(tmp_path: Path, other: str) -> None:
    tools = agent(tmp_path, Script()).tools
    tools.approve = lambda *_: True
    raw = json.dumps(dict(files=[dict(path=p, content="new") for p in ("a", other)]))
    assert not (await tools.dispatch("batch_write", raw))["ok"]
    assert not (tmp_path / "a").exists()


async def test_batch_write_no_false_completion(tmp_path: Path) -> None:
    a = agent(tmp_path, Script(Reply("done"), Reply("done")))
    a.state.task = "Use batch_write to create two files"
    assert "Task incomplete" in await a.run()
