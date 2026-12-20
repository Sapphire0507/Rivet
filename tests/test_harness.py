import asyncio
import json
from pathlib import Path

import pytest
from test_agent import Script, calls

from rivet.agent import State
from rivet.config import Server, load
from rivet.contracts import complete_plan, scope_of, validate_project
from rivet.gateway import Reply
from rivet.memory import Store
from rivet.process import resolve_program
from rivet.runtime import Runtime
from rivet.workspace import Denied, Root


@pytest.fixture
def db(tmp_path):
    store = Store(tmp_path / "db.sqlite", Root(tmp_path, load()))
    yield store
    store.db.close()


def registry(db, approve=True):
    state = State("review", "smoke")
    return Runtime(db, lambda _: Script(), lambda *_: approve, lambda _: None).registry(
        state, 0, state
    )


def test_contract(db, monkeypatch):
    monkeypatch.delenv("VIRTUAL_ENV", raising=False)
    assert Path(resolve_program("python")).is_file()
    text = "Build a functional expense tracker inside a new directory called expense_tracker/.\n - README.md for documentation.\nDo not modify anything outside expense_tracker/."
    scope = scope_of(text)
    assert scope == "expense_tracker"
    files = [dict(path="main.py", action="CLI")]
    complete_plan(scope, text, files)
    assert [f["path"] for f in files] == [
        "expense_tracker/main.py",
        "expense_tracker/README.md",
    ]
    for code in [
        "def main(): pass",
        "def test_one(): assert 300",
        "import expenses\ndef test_two(): expenses.missing()",
    ]:
        with pytest.raises(Denied):
            validate_project(
                db.root,
                text,
                {"test_expenses.py": code, "expenses.py": "def add(): return 1"},
            )


async def test_scoped_command(db):
    reg = registry(db)
    reg.scope = "app"
    db.root.write("app/data.txt", "ok")
    db.root.write("other.txt", "private")
    for tool, args in [
        ("write_file", dict(path="bad.py", content="pass")),
        ("batch_write", dict(files=[dict(path="bad.py", content="x")])),
        ("move_file", dict(path="app/data.txt", destination="bad.txt")),
        ("run_command", dict(program="true", cwd="elsewhere")),
    ]:
        assert not (await reg.dispatch(tool, json.dumps(args)))["ok"]
    code = """import os, pathlib
assert not pathlib.Path('../other.txt').exists()
assert not pathlib.Path('/home/siddharth').exists()
assert not pathlib.Path('/proc/self/fd/4').exists()
pathlib.Path('result').write_text('ok')
"""
    res = await reg.dispatch(
        "run_command", json.dumps(dict(program="python", args=["-c", code]))
    )
    assert res["ok"], res
    assert db.root.read("app/result") == "ok"


async def test_verified_local_creation(db):
    source = "import unittest\nclass T(unittest.TestCase):\n def test_value(self): self.assertEqual(1+1,2)"
    script = Script(
        calls(
            (
                "plan_implementation",
                json.dumps(
                    dict(
                        approach="Test",
                        files=[dict(path="test_basic.py", action="test")],
                    )
                ),
            )
        ),
        calls(
            ("write_file", json.dumps(dict(path="app/test_basic.py", content=source)))
        ),
        Reply("verified"),
    )
    s = State(
        "Build a project inside a new directory called app/. Use only the standard library. Run the tests. Do not modify anything outside app/.",
        "smoke",
    )
    runtime = Runtime(db, lambda _: script, lambda *_: True, lambda _: None)
    await runtime.run(s)
    assert s.status == "checks_passed" and len(script.sent) == 3
    assert s.checks[-1]["program"] == "/usr/bin/python3"
    assert all(t["status"] == "done" for t in s.todos)


async def test_parallel(db):
    entered = 0
    ready = asyncio.Event()

    class Fake:
        async def chat(self, messages, tools, *args):
            nonlocal entered
            assert not any(
                t["function"]["name"] in ("write_file", "delegate", "run_command")
                for t in tools
            )
            entered += 1
            if entered == 2:
                ready.set()
            await asyncio.wait_for(ready.wait(), 3)
            return Reply("review")

    parent = State("review", "smoke")
    rt = Runtime(db, lambda _: Fake(), lambda *_: False, lambda _: None)
    reg = rt.registry(parent, 0, parent)
    jobs = [
        dict(role="reviewer", task="Review a"),
        dict(role="planner", task="Review b"),
    ]
    result = await reg.dispatch("parallel_review", json.dumps(dict(jobs=jobs)))
    assert result["ok"] and parent.iterations == 2
    assert len({v["id"] for v in json.loads(result["output"])}) == 2
    parent.iterations = db.root.cfg.agent.iterations - 1
    assert not (await reg.dispatch("parallel_review", json.dumps(dict(jobs=jobs))))[
        "ok"
    ]


def test_memory(db):
    i = db.remember("semantic", "Python runner", "agent", 0.7, 1)
    db.revise(i, 1, "Python3 runner", "user", confirmed=True)
    assert db.notes("runner python3")[0]["confirmed"]
    assert db.history(i)[0]["body"] == "Python runner"
    with pytest.raises(Denied):
        db.revise(i, 1, "stale", "agent")
    db.revise(i, 2, "obsolete", "agent", False)
    assert not db.notes() and not db.notes(all_states=True)[0]["valid"]
    db.forget_note(i)
    assert not db.history(i)


async def test_mcp(db, monkeypatch):
    script = db.root.path / "fixture.py"
    script.write_text("""import sys,json,os
assert not os.path.exists('/home/siddharth')
assert 'GROQ_API_KEY' not in os.environ
for line in sys.stdin:
 p=json.loads(line)
 if 'id' not in p:continue
 data={'initialize':dict(protocolVersion='2025-06-18',capabilities={'tools':{},'resources':{}}),'tools/list':dict(tools=[dict(name='echo')]),'resources/list':dict(resources=[dict(uri='file://fixture')]),'tools/call':dict(content=[dict(type='text',text=os.environ['RIVET_MCP_TOKEN'])]),'resources/read':dict(contents=[dict(text='ok')])}
 print(json.dumps(dict(jsonrpc='2.0',id=p['id'],result=data[p['method']])),flush=True)
""")
    db.root.cfg.mcp["test"] = Server(
        script=str(script),
        enabled=True,
        tools=["echo"],
        resources=["file://fixture"],
        auth_env="RIVET_MCP_TEST",
    )
    monkeypatch.setenv("RIVET_MCP_TEST", "private_value")
    raw = json.dumps(dict(server="test"))
    assert (await registry(db, False).dispatch("mcp_request", raw))[
        "output"
    ] == "rejected"
    reg = registry(db)
    for action, name, want in [
        ("inspect", None, "connected"),
        ("call", "echo", "redacted"),
        ("read", "file://fixture", "ok"),
    ]:
        r = await reg.dispatch(
            "mcp_request", json.dumps(dict(server="test", action=action, name=name))
        )
        assert r["ok"] and want in r["output"], r
    assert not (
        await reg.dispatch(
            "mcp_request", json.dumps(dict(server="test", action="call", name="bad"))
        )
    )["ok"]


async def test_repair_after_test_failure(db):
    source = "import unittest\nclass T(unittest.TestCase):\n def test_value(self): self.assertEqual(1+1,2)"
    plan = dict(
        approach="split test and business logic",
        files=[
            dict(path="calc.py", action="addition"),
            dict(path="test_calc.py", action="test"),
        ],
    )
    files = [
        dict(path="demo/calc.py", content="def add(a,b): return a-b"),
        dict(
            path="demo/test_calc.py",
            content="import calc\n" + source.replace("1+1", "calc.add(1,1)"),
        ),
    ]
    script = Script(
        calls(("plan_implementation", json.dumps(plan))),
        calls(("batch_write", json.dumps(dict(files=files)))),
        calls(("read_file", '{"path":"demo/calc.py"}')),
        calls(("edit_file", '{"path":"demo/calc.py","old":"a-b","new":"a+b"}')),
        Reply("done"),
    )
    rt = Runtime(db, lambda _: script, lambda *_: True, lambda _: None)
    s = State(
        "Build a project inside a new folder called demo/. Use only the standard library. Run the tests and fix failures.",
        "smoke",
    )
    await rt.run(s)
    assert [c["status"] for c in s.checks] == [1, 0]
    assert s.status == "checks_passed"
    assert s.events[3]["inspected"] == ["demo/calc.py", "demo/test_calc.py"]
    previous = s.work.id
    s.messages.append(dict(role="user", content="try and run the tests again"))
    script.queue.append(Reply("verified"))
    await rt.run(s)
    assert s.work.id == previous and len(s.checks) == 3 and s.todos


async def test_truncated_generation_usage(db):
    import httpx
    from test_ollama import response

    from rivet.gateway import Gateway

    cfg = db.root.cfg
    sizes = []

    def handler(req):
        sizes.append(json.loads(req.content)["options"]["num_predict"])
        if len(sizes) == 1:
            return response("partial", "length")
        return response('{"path":"file.txt","content":"ok"}')

    provider = Gateway(
        cfg.providers["ollama"], cfg.models["smoke"], httpx.MockTransport(handler)
    )
    s = State("Create file.txt containing ok", "smoke")
    await Runtime(db, lambda _: provider, lambda *_: True, lambda _: None).run(s)
    assert sizes == [768, 1536]
    assert sum(e.get("usage", {}).get("total_tokens", 0) for e in s.events) == 66


async def test_desktop_settings_and_memory(db, monkeypatch, tmp_path):
    from rivet import config
    from rivet.desktop import Bridge

    monkeypatch.setattr(config, "HOME", tmp_path / "prefs")
    monkeypatch.delenv("RIVET_DESKTOP_CONFIG", raising=False)
    bridge = Bridge()
    prefs = {
        "workers": 3,
        "isolate": True,
        "servers": {"local": {"script": "/example.py"}},
    }
    await bridge.execute(dict(action="runtime_preferences", preferences=prefs), db)
    loaded = load()
    assert (
        loaded.agent.workers == 3
        and loaded.security.isolation == "bubblewrap"
        and not loaded.mcp["local"].enabled
    )
    i = db.remember("project", "Build", "agent")
    await bridge.execute(
        dict(
            action="revise_note",
            note=i,
            revision=1,
            valid=True,
            confirmed=True,
            body="Build test",
        ),
        db,
    )
    assert db.notes()[0]["confirmed"]
    assert (await bridge.execute(dict(action="note_history", note=i), db))[0][
        "body"
    ] == "Build"


def test_batch_profile_and_cli_evidence(db):
    s = State("Execute three example CLI operations", "smoke")
    s.work.begin(s.task)
    s.events = [dict(tool="batch_write", ok=False)] * 4
    db.save(s)
    assert (
        db.experience("smoke")["prefer_single"]
        and not db.experience("local4")["prefer_single"]
    )
    for cmd in ("add", "add", "list"):
        s.work.observe(
            "run_command",
            json.dumps(dict(args=["main.py", cmd])),
            dict(ok=True, output='{"stdout":"ok"}'),
        )
    assert "1 more" in s.work.unmet(s, False)


async def test_review_cancellation(db):
    started = asyncio.Event()
    closed = []

    class Slow:
        async def chat(self, *args):
            started.set()
            try:
                await asyncio.sleep(20)
            finally:
                closed.append(True)

    parent = State("review", "smoke")
    reg = Runtime(db, lambda _: Slow(), lambda *_: False, lambda _: None).registry(
        parent, 0, parent
    )
    jobs = [
        dict(role="reviewer", task="Review a"),
        dict(role="planner", task="Review b"),
    ]
    task = asyncio.create_task(
        reg.dispatch("parallel_review", json.dumps(dict(jobs=jobs)))
    )
    await asyncio.wait_for(started.wait(), 2)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert closed
    for e in parent.events:
        child = db.get(e["child"])
        assert child.status == "cancelled" and child.coordinator == parent.id


async def test_empty_suite_and_unknown_executable(db):
    reg = registry(db)
    reg.scope = "app"
    db.root.write("app/main.py", "print(1)")
    r = await reg.dispatch(
        "run_command",
        json.dumps(
            dict(program="python", args=["-m", "unittest", "discover"], verify=True)
        ),
    )
    assert not r["ok"] and "No tests discovered" in r["output"]
    r = await reg.dispatch("run_command", '{"program":"missing_rivet_runtime"}')
    assert not r["ok"] and "Executable missing" in r["output"]


async def test_resume_unscoped_checklist(db):
    db.root.cfg.agent.auto_batch = False
    objective = "Build a Python app using only the standard library. Create a module and a unittest file. Run the tests."
    files = [
        dict(path="calc.py", action="addition"),
        dict(path="test_calc.py", action="unit tests"),
    ]
    plan = calls(
        (
            "plan_implementation",
            json.dumps(dict(approach="implement then test", files=files)),
        )
    )
    source = "def add(a,b): return a+b"
    first = calls(("write_file", json.dumps(dict(path="calc.py", content=source))))

    class Pause(Script):
        async def chat(self, *args):
            if not self.queue:
                raise asyncio.CancelledError()
            return await super().chat(*args)

    script = Pause(plan, first)
    state = State(objective, "smoke")
    events = []
    rt = Runtime(db, lambda _: script, lambda *_: True, events.append)
    with pytest.raises(asyncio.CancelledError):
        await rt.run(state)
    state = db.get(state.id)
    assert [t["status"] for t in state.todos] == ["done", "active", "pending"]
    state.messages.append({"role": "user", "content": "continue"})
    state.iterations = db.root.cfg.agent.iterations
    test = "import unittest, calc\nclass Tests(unittest.TestCase):\n def test_add(self): self.assertEqual(calc.add(1,2),3)"
    script = Script(
        calls(("write_file", json.dumps(dict(path="test_calc.py", content=test)))),
        Reply("Verified"),
    )
    events.clear()
    await rt.run(state)
    assert db.root.read("calc.py").strip() == source
    assert all(t["status"] == "done" for t in state.todos)
    assert state.latest_check()["status"] == 0
    assert [t["status"] for t in next(e["todos"] for e in events if "todos" in e)] == [
        "done",
        "active",
        "pending",
    ]


def test_manifest_and_cli_validation(db):
    from rivet.planning import python_manifest

    prompt = "Build a CLI. Create these files:\ncore.py for math\ncli.py for python3 cli.py add 1 2\nRun the tests."
    assert [f["path"] for f in python_manifest(prompt)] == ["core.py", "cli.py"]
    assert not python_manifest("Do not " + prompt)
    for code in ("import core", "if __name__ == '__main__': main()"):
        with pytest.raises(Denied):
            validate_project(db.root, prompt, {"cli.py": code})
    validate_project(db.root, prompt, {"cli.py": "from core import main\nmain()"})
    with pytest.raises(Denied):
        validate_project(
            db.root, "at least four unittest tests", {"test_core.py": "import unittest"}
        )


async def test_stop_during_commit_records_receipt(db, monkeypatch):
    from rivet.tools import Registry

    entered = asyncio.Event()
    release = asyncio.Event()
    dispatch = Registry.dispatch

    async def held(self, name, raw):
        result = await dispatch(self, name, raw)
        if name == "write_file":
            entered.set()
            await release.wait()
        return result

    monkeypatch.setattr(Registry, "dispatch", held)
    state = State("Create result.txt containing hello", "smoke")
    script = Script(
        calls(("write_file", json.dumps(dict(path="result.txt", content="hello"))))
    )
    rt = Runtime(db, lambda _: script, lambda *_: True, lambda _: None)
    task = asyncio.create_task(rt.run(state))
    await asyncio.wait_for(entered.wait(), 5)
    task.cancel()
    release.set()
    with pytest.raises(asyncio.CancelledError):
        await task
    saved = db.get(state.id)
    assert saved.status == "cancelled"
    assert saved.todos[0]["status"] == "done"
    assert saved.changed == ["result.txt"]
    assert saved.work.wrote
