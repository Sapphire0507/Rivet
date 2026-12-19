import json

import pytest
from test_agent import Script, calls

from rivet.agent import State
from rivet.config import load
from rivet.discovery import detected
from rivet.gateway import Failure
from rivet.local_steps import prepare_draft, repair_python_draft
from rivet.memory import Store
from rivet.runtime import Runtime
from rivet.workspace import Root


def test_compile_gated_repairs():
    code = "def output(value):\n    print(f'Label {value}:\n')\n    return {'value': value}}\n"
    corrected = repair_python_draft(code)
    assert (
        corrected
        == "def output(value):\n    print(f'Label {value}:\\n')\n    return {'value': value}\n"
    )
    compile(corrected, "file.py", "exec")
    for other in [
        "print('foo')\n",
        "if value:",
        "print('foo\n')\nx =",
        "print('foo\nmore')",
        "x={'key': 4}",
    ]:
        assert repair_python_draft(other) == other


def test_never_relax_explicit_or_reordered_batch():
    for path, enabled in [("a.py", False), ("b.py", True)]:
        raw = json.dumps(dict(files=[dict(path=path, content="print(1)}")]))
        fn = dict(name="batch_write", arguments=raw)
        assert prepare_draft(fn, ["a.py", "b.py"], enabled) == (2, [])
        assert fn["arguments"] == raw


@pytest.mark.parametrize("consent", [True, False])
async def test_partial_plan_preserves_consent_and_next_file(tmp_path, consent):
    cfg = load()
    cfg.models["testcoder"] = detected(
        "ollama", "qwen2.5-coder:0.5b-instruct-q8_0", {}, True
    )
    db = Store(tmp_path / ".db", Root(tmp_path, cfg))
    cfg.agent.iterations = 3
    first = "def output(x):\n    print(f'UNIQUE_SOURCE {x}:\n')}\n"
    script = Script(
        calls(
            (
                "plan_implementation",
                json.dumps(
                    dict(
                        approach="modules",
                        files=[
                            dict(path=n, action="create")
                            for n in ("main.py", "other.py")
                        ],
                    )
                ),
            )
        ),
        calls(
            (
                "batch_write",
                json.dumps(dict(files=[dict(path="demo/main.py", content=first)])),
            )
        ),
        calls(("write_file", json.dumps(dict(path="demo/other.py", content="x=1")))),
    )
    approved = []
    state = State(
        "Build a functional project inside a new directory called demo/. Do not modify anything outside demo/.",
        "testcoder",
    )
    runtime = Runtime(
        db,
        lambda _: script,
        lambda _, n, a: not approved.append(a) and consent,
        lambda _: None,
    )
    with pytest.raises(Failure, match="iteration limit|rejected"):
        await runtime.run(state)
    assert approved[0]["files"][0]["content"] == repair_python_draft(first)
    assert any(e.get("repair") for e in state.events)
    if consent:
        assert "UNIQUE_SOURCE" not in str(script.sent[-1])
        assert "UNIQUE_SOURCE" in str(db.get(state.id).messages)
        assert db.root.read("demo/other.py") == "x=1"
        assert state.todos[0]["status"] == state.todos[1]["status"] == "done"
    else:
        assert not (tmp_path / "demo").exists()
    db.db.close()


def test_markdown_roundtrip_and_incomplete_drafts():
    fence = "```"
    for language in ("python", "Python", "py", ""):
        source = f"{fence}{language}\nclass Expenses:\n    items = []\n{fence}"
        assert repair_python_draft(source) == "class Expenses:\n    items = []\n"
    for text in (
        f"{fence}python\nif x:\n{fence}",
        f"{fence}python\nx=1",
        f"{fence}js\nx=1\n{fence}",
        "Explanation\n" + source,
        source + "\n" + source,
    ):
        assert repair_python_draft(text) == text


async def test_fenced_coder_draft_before_approval(tmp_path):
    from rivet.contracts import api_summary

    cfg = load()
    cfg.models["coder"] = detected(
        "ollama", "qwen2.5-coder:1.5b-instruct-q4_K_M", {}, True
    )
    assert cfg.models["coder"].output == 1536
    assert cfg.models["coder"].context == 6144
    db = Store(tmp_path / ".db", Root(tmp_path, cfg))
    code = "class Expenses:\n    def add(self, amount): return amount\n"
    script = Script(
        calls(
            (
                "write_file",
                json.dumps(
                    dict(path="expenses.py", content="```python\n" + code + "```")
                ),
            )
        )
    )
    approved = []
    try:
        state = State("Create expenses.py containing an Expenses class", "coder")
        await Runtime(
            db, lambda _: script, lambda _, n, a: not approved.append(a), lambda _: None
        ).run(state)
        assert len(script.sent) == 1 and approved[0]["content"] == code == db.root.read(
            "expenses.py"
        )
        assert "expenses.Expenses.add(amount)" in api_summary({"expenses.py": code})
    finally:
        db.db.close()


async def test_retry_keeps_correct_file_active(tmp_path):
    cfg = load()
    cfg.agent.iterations = 2
    cfg.agent.auto_batch = False
    db = Store(tmp_path / ".db", Root(tmp_path, cfg))
    plan = dict(
        approach="modules",
        files=[
            dict(path=p, action="implement")
            for p in ("business.py", "test_business.py")
        ],
    )
    script = Script(
        calls(("plan_implementation", json.dumps(plan))),
        calls(
            ("write_file", json.dumps(dict(path="demo/business.py", content="def x(:")))
        ),
    )
    s = State(
        "Build a functional project inside a new directory called demo/. Run the tests.",
        "smoke",
    )
    rt = Runtime(db, lambda _: script, lambda *_: True, lambda _: None)
    try:
        with pytest.raises(Failure, match="iteration limit"):
            await rt.run(s)
        assert [t["status"] for t in s.todos] == ["active", "pending", "pending"]
        assert not (tmp_path / "demo").exists()
    finally:
        db.db.close()


async def test_retry_plain_source_binds_path(tmp_path):
    from rivet.gateway import Reply

    cfg = load()
    cfg.models["qcoder"] = detected(
        "ollama", "qwen2.5-coder:1.5b-instruct-q4_K_M", {}, True
    )
    db = Store(tmp_path / ".db", Root(tmp_path, cfg))
    first = calls(
        (
            "write_file",
            json.dumps(dict(path="item.py", content="```python\nraise ValueError(")),
        )
    )
    script = Script(
        first, Reply('```python\ndef check():\n    raise ValueError("invalid")\n```')
    )
    seen = []
    state = State(
        "Create item.py containing a function that raises ValueError", "qcoder"
    )
    try:
        await Runtime(
            db, lambda _: script, lambda _, n, a: not seen.append(a), lambda _: None
        ).run(state)
        assert len(seen) == 1 and seen[0]["path"] == "item.py"
        assert 'raise ValueError("invalid")' in db.root.read("item.py")
        assert any(e.get("strategy") == "python source" for e in state.events)
    finally:
        db.db.close()


def test_named_block_only():
    from rivet.local_steps import Creation, labeled_module

    main = "```python\n# demo/main.py\nprint(1)\n```\n"
    test = "```python\n# demo/test_main.py\nimport main\n```\n"
    path = "demo/test_main.py"
    assert (
        labeled_module(main + "Tests\n" + test + "End", path)
        == "# demo/test_main.py\nimport main\n"
    )
    for reply in (
        main,
        main + test + test,
        main + test.replace("demo/", "elsewhere/"),
        test + main[:-4],
    ):
        assert labeled_module(reply, path) == reply
    assert "Wrong module" in Creation(paths=[path]).validate(
        json.dumps(dict(path=path, content=repair_python_draft(main)))
    )


def test_fenced_test_with_commentary_and_missing_sibling_imports():
    from rivet.local_steps import Creation

    path = "demo/test_expenses.py"
    code = (
        "```python\nfrom __future__ import annotations\nimport unittest\n"
        "class TestExpenses(unittest.TestCase):\n"
        "    def test_add(self):\n"
        "        x = storage.Storage()\n"
        "        self.assertTrue(expenses.add(x))\n"
        "```\nThis tests the `add` function."
    )
    fn = dict(name="write_file", arguments=json.dumps(dict(path=path, content=code)))
    completed = ["demo/expenses.py", "demo/storage.py", "elsewhere/other.py"]
    assert prepare_draft(fn, [path], False, completed) == (1, [path])
    source = json.loads(fn["arguments"])["content"]
    assert source.startswith(
        "from __future__ import annotations\nimport expenses\nimport storage\n"
    )
    assert "This tests" not in source
    assert not Creation(paths=[path], completed=completed, unittest=True).validate(
        fn["arguments"]
    )
    compile(source, path, "exec")


async def test_identical_rejected_source_stops_after_targeted_retry(tmp_path):
    from rivet.gateway import Reply

    cfg = load()
    cfg.models["coder"] = detected(
        "ollama", "qwen2.5-coder:1.5b-instruct-q4_K_M", {}, True
    )
    db = Store(tmp_path / ".db", Root(tmp_path, cfg))
    bad = "def broken(:"
    script = Script(
        calls(("write_file", json.dumps(dict(path="item.py", content=bad)))),
        Reply(bad),
        Reply(bad),
    )
    state = State("Create item.py containing a helper", "coder")
    try:
        with pytest.raises(Failure, match="Repeated rejected draft"):
            await Runtime(db, lambda _: script, lambda *_: False, lambda _: None).run(
                state
            )
        assert len(script.sent) == 2
        assert "Correction 1" in str(script.sent[-1])
        assert not (tmp_path / "item.py").exists()
    finally:
        db.db.close()


def test_recovery_requires_matching_rejection_and_objective():
    from rivet.local_steps import recover_fenced_test

    path = "demo/test_f.py"
    source = "```python\nimport f\n```\nExplanation."
    messages = [
        calls(("write_file", json.dumps(dict(path=path, content=source)))).message(),
        dict(
            role="tool",
            tool_call_id="0",
            content=json.dumps(
                dict(
                    operation=5,
                    output="Expected a single complete Python module for " + path,
                )
            ),
        ),
    ]
    events = [dict(operation=5, objective_id="one", tool="write_file", invalid=True)]
    assert recover_fenced_test(messages, events, "one", path) == source
    assert recover_fenced_test(messages, events, "two", path) is None
    assert recover_fenced_test(messages, events, "one", "demo/test_g.py") is None
    messages[-1]["content"] = json.dumps(dict(operation=5, output="rejected"))
    assert recover_fenced_test(messages, events, "one", path) is None
