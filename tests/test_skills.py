import pytest

from rivet.agent import Agent, State
from rivet.config import load
from rivet.gateway import Failure, Reply
from rivet.memory import Store
from rivet.skills import CATALOG, Library, constrain_batch, route
from rivet.tools import Registry
from rivet.workspace import Root


def test_route():
    assert len(CATALOG) == 12
    assert route(plan=True) == ["implementation-plan"]
    assert route(path="lib.py", todos=True) == ["create-file", "python", "todo"]
    assert route(path="app.py", failure="syntax", todos=True) == [
        "syntax-repair",
        "create-file",
        "python",
    ]
    assert route(path="test_x.py", tests=True, disabled={"create-file"}) == [
        "unit-tests"
    ]
    assert route(check=True, failure="command") == ["debug", "verification"]
    assert route(done=True) == ["completion-review"]
    assert route(failure="truncated") == ["truncation-recovery"]
    assert route(inspection=True) == ["explore"]
    assert route() == []


def test_workspace_settings(tmp_path):
    cfg = load()
    db = Store(tmp_path / "store", Root(tmp_path, cfg))
    library = Library(db)
    library.change("todo", False)
    library.change("my-guide", True, "Example")
    for name, body in [
        ("python", "new"),
        ("../x", "test"),
        ("x", "a" * 8193),
        ("my-guide", "new"),
        ("x", ""),
    ]:
        with pytest.raises(Failure):
            library.change(name, True, body)
    assert Library(db).disabled == {"todo"}
    db.db.close()
    (tmp_path / "other").mkdir()
    other = Store(tmp_path / "store", Root(tmp_path / "other", cfg))
    assert not Library(other).disabled and not Library(other).imports
    other.db.close()


def test_batch_grammar(tmp_path):
    reg = Registry(Root(tmp_path, load()), lambda *_: False)
    schema = reg.schemas({"batch_write"})
    params = constrain_batch(schema, ["x", "y"])[0]["function"]["parameters"]
    assert params["$defs"]["Write"]["properties"]["path"]["enum"] == ["x", "y"]
    assert params["properties"]["files"]["maxItems"] == 2
    assert schema == reg.schemas({"batch_write"})


async def test_import_scope_and_activity(tmp_path):
    store = Store(tmp_path / "store", Root(tmp_path, load()))
    library = Library(store)
    library.change("sample", True, "Answer using bullets")

    class Provider:
        async def chat(self, messages, tools, emit=None):
            assert "Answer using bullets" not in messages[0]["content"]
            assert any(
                "Answer using bullets" in m["content"]
                for m in messages
                if m["role"] == "user"
            )
            return Reply("Hi", usage={"total_tokens": 10})

    reg = Registry(store.root, lambda *_: False)
    reg.library = library
    state = State("@sample say hello", "local4")
    await Agent(state, Provider(), reg, store.save, lambda _: None).run()
    row = next(r for r in library.view() if r["name"] == "sample")
    assert (row["turns"], row["tokens"]) == (1, 10)
    store.db.close()
