import json
from pathlib import Path

import httpx
import pytest

from rivet.agent import State
from rivet.config import load
from rivet.gateway import Data, Failure, Gateway
from rivet.local_steps import Creation
from rivet.memory import Store
from rivet.ollama import decode
from rivet.runtime import Runtime
from rivet.workspace import Root


def response(content: str, reason: str = "stop") -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "message": {"role": "assistant", "content": content},
            "done": True,
            "done_reason": reason,
            "model": "qwen3:0.6b",
            "prompt_eval_count": 24,
            "eval_count": 9,
            "eval_duration": 1000000000,
        },
    )


async def test_native_write(tmp_path: Path) -> None:
    cfg = load()
    cfg.agent.auto_batch = False
    requests = []

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.url.path == "/api/chat"
        payload = json.loads(req.content)
        requests.append(payload)
        assert payload["think"] is False and payload["keep_alive"] == "10m"
        assert payload["options"] == {
            "temperature": 0,
            "num_ctx": 4096,
            "num_thread": 2,
            "num_predict": 768,
        }
        path = payload["format"]["properties"]["path"]["enum"][0]
        return response(json.dumps({"path": path, "content": "generated"}))

    root = Root(tmp_path, cfg)
    store = Store(tmp_path / ".db", root)
    gateway = Gateway(
        cfg.providers["ollama"], cfg.models["smoke"], httpx.MockTransport(handler)
    )
    approved = []

    def approve(level: str, name: str, args: Data) -> bool:
        approved.append((level, name, args["path"]))
        return True

    runtime = Runtime(store, lambda _: gateway, approve, lambda _: None)
    state = State(
        "Create demo/file.py with a function, then demo/README.md describing it.",
        "smoke",
    )
    answer = await runtime.run(state)
    assert len(requests) == 2 and state.status == "unverified" and "No checks" in answer
    assert approved == [
        ("modify", "write_file", "demo/file.py"),
        ("modify", "write_file", "demo/README.md"),
    ]
    assert root.read("demo/file.py") == "generated"
    assert state.events[0]["usage"]["total_tokens"] == 33
    assert state.events[0]["eval_duration"] == 1000000000
    store.db.close()


@pytest.mark.parametrize(
    "path,reason",
    [("demo.py", "stop"), ("../escape.py", "stop"), ("demo.py", "length")],
)
async def test_rejected_write(path: str, reason: str, tmp_path: Path) -> None:
    cfg = load()
    store = Store(tmp_path / ".db", Root(tmp_path, cfg))
    gateway = Gateway(
        cfg.providers["ollama"],
        cfg.models["smoke"],
        httpx.MockTransport(
            lambda _: response(json.dumps({"path": path, "content": "x"}), reason)
        ),
    )
    runtime = Runtime(store, lambda _: gateway, lambda *_: False, lambda _: None)
    with pytest.raises(Failure):
        await runtime.run(State("Create demo.py containing a function.", "smoke"))
    assert not (tmp_path / "demo.py").exists()
    store.db.close()


async def test_stream_and_tags() -> None:
    cfg = load()

    def handle(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "test"}]})
        assert json.loads(req.content)["stream"]
        return httpx.Response(
            200,
            text="\n".join(
                json.dumps(
                    {
                        "message": {"role": "assistant", "content": part},
                        "done": part == "lo",
                    }
                )
                for part in ("hel", "lo")
            ),
        )

    client = Gateway(
        cfg.providers["ollama"], cfg.models["lfm700"], httpx.MockTransport(handle)
    )
    assert await client.models() == [{"id": "test"}]
    chunks: list[str] = []
    assert (await client.chat([], [], chunks.append)).text == "hello"
    assert chunks == ["hel", "lo"]


def test_explicit_paths_only() -> None:
    assert not Creation.parse("Explain how to create config.py").paths
    assert not Creation.parse("Create a.py if needed").paths
    assert not Creation.parse("Create ../bad.py").paths
    assert not Creation.parse("Create script.py then run tests").receipt_only
    plan = Creation.parse(
        "Create a folder called demo.\n1. a.py — code\n2. b.py — tests\nRun the tests."
    )
    assert plan.paths == ["demo/a.py", "demo/b.py"] and not plan.receipt_only


def test_action_validation() -> None:
    tools = [{"function": {"name": "list_files"}}, {"function": {"name": "read_file"}}]
    with pytest.raises(Failure):
        decode('{"run_command":{"program":"true"}}', tools)
    with pytest.raises(Failure):
        decode('{"list_files":{},"read_file":{}}', tools)
    assert (
        decode('{"list_files":{}}', tools).calls[0]["function"]["name"] == "list_files"
    )


async def test_syntax_repair_and_verification(tmp_path: Path) -> None:
    cfg = load()
    store = Store(tmp_path / ".db", Root(tmp_path, cfg))
    replies = iter(
        [
            {"path": "add.py", "content": "add(a,b) = a+b"},
            {"path": "add.py", "content": "def add(a,b): return a+b"},
            {"program": "true", "args": [], "verify": True},
            {"answer": "Command exited successfully."},
        ]
    )

    def handler(req: httpx.Request) -> httpx.Response:
        item = next(replies)
        if item.get("content", "").startswith("def "):
            assert "syntax error" in req.content.decode()
        return response(json.dumps(item))

    client = Gateway(
        cfg.providers["ollama"], cfg.models["smoke"], httpx.MockTransport(handler)
    )
    approvals = []

    def allow(level: str, name: str, args: Data) -> bool:
        approvals.append(name)
        return name == "write_file" or args["program"].endswith("/true")

    rt = Runtime(store, lambda _: client, allow, lambda _: None)
    s = State("Create add.py with a sum function.\nRun the tests.", "smoke")
    await rt.run(s)
    assert s.status == "checks_passed" and approvals == ["write_file", "run_command"]
    assert (tmp_path / "add.py").read_text().startswith("def add")
    store.db.close()


async def test_interrupted_stream() -> None:
    cfg = load()
    client = Gateway(
        cfg.providers["ollama"],
        cfg.models["lfm700"],
        httpx.MockTransport(
            lambda _: httpx.Response(
                200,
                text='{"message":{"role":"assistant","content":"hello"},"done":false}',
            )
        ),
    )
    with pytest.raises(Failure, match="interrupted"):
        await client.chat([], [], print)


async def test_remote_options_are_separate() -> None:
    cfg = load()

    def check(req: httpx.Request) -> httpx.Response:
        assert req.url.path == "/v1/chat/completions"
        payload = json.loads(req.content)
        assert not set(payload).intersection(
            {"options", "keep_alive", "think", "format"}
        )
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {"role": "assistant", "content": "hi"},
                        "finish_reason": "stop",
                    }
                ]
            },
        )

    client = Gateway(
        cfg.providers["local"], cfg.models["local4"], httpx.MockTransport(check)
    )
    assert (await client.chat([], [])).text == "hi"


def test_generated_test_requires_matching_import() -> None:
    plan = Creation(paths=["demo/test_add.py"], completed=["demo/add.py"])

    def validate(content: str) -> str:
        return plan.validate(json.dumps({"path": plan.paths[0], "content": content}))

    assert "Import add" in validate("assert 2+2 == 4")
    assert not validate("from add import add\nassert add(2,2) == 4")


def test_preview_protects_unseen_lines(tmp_path: Path) -> None:
    from rivet.tools import Registry
    from rivet.workspace import Denied

    registry = Registry(Root(tmp_path, load()), lambda *_: True)
    registry.preview_bytes = 5
    path = tmp_path / "sample.txt"
    path.write_text("start middle end")
    registry.read(path.name)
    with pytest.raises(Denied):
        registry.write(path.name, "replacement")
    registry.edit(path.name, "end", "finish")
    assert path.read_text() == "start middle finish"


def test_exact_unittest_command_and_discovery() -> None:
    plan = Creation.parse(
        "Create demo/add.py then demo/test_add.py\nRun python -m unittest discover -s demo."
    )
    assert plan.command == ["python", "-m", "unittest", "discover", "-s", "demo"]
    plan.observe({"ok": True})
    for code, reason in [
        ("import add\nadd(1,2)", "calling the module"),
        ("import add\nclass Tests(unittest.TestCase): pass", "import unittest"),
    ]:
        assert reason in plan.validate(
            json.dumps({"path": plan.paths[0], "content": code})
        )
    assert "test methods" in plan.validate(
        json.dumps({"path": "demo/test_add.py", "content": "import add\nadd.add(2,3)"})
    )


async def test_automatic_batch_creation(tmp_path: Path) -> None:
    cfg = load()
    requests = []

    def handler(req: httpx.Request) -> httpx.Response:
        payload = json.loads(req.content)
        requests.append(payload)
        assert "files" in payload["format"]["properties"]
        return response(
            json.dumps(
                {
                    "files": [
                        {"path": "demo/a.py", "content": "answer=42"},
                        {"path": "demo/b.md", "content": "hello"},
                    ]
                }
            )
        )

    store = Store(tmp_path / ".db", Root(tmp_path, cfg))
    gateway = Gateway(
        cfg.providers["ollama"], cfg.models["smoke"], httpx.MockTransport(handler)
    )
    approved = []
    runtime = Runtime(
        store,
        lambda _: gateway,
        lambda _, name, args: not approved.append(name),
        lambda _: None,
    )
    state = State("Create demo/a.py and demo/b.md", "smoke")
    await runtime.run(state)
    assert len(requests) == 1 and approved == ["batch_write"]
    assert state.changed == ["demo/a.py", "demo/b.md"]
    assert [t["status"] for t in state.todos] == ["done", "done"]
    store.db.close()
