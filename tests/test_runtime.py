from pathlib import Path

from test_agent import Script, calls

from rivet.agent import State
from rivet.config import load
from rivet.gateway import Reply
from rivet.memory import Store
from rivet.runtime import Runtime
from rivet.workspace import Root


async def test_roles(tmp_path: Path) -> None:
    cfg = load()
    cfg.agent.depth = 1
    store = Store(tmp_path / ".test.sqlite", Root(tmp_path, cfg))
    provider = Script(
        calls(("delegate", '{"role":"reviewer","task":"review"}')),
        Reply("reviewed"),
        Reply("finished"),
    )
    runtime = Runtime(store, lambda _: provider, lambda *_: False, lambda _: None)
    s = State("Delegate a review to the reviewer", "local4")
    assert await runtime.run(s) == "finished"
    assert len(store.sessions()) == 2
    assert s.iterations == 3 and s.calls == 1
    assert "reviewer" in provider.sent[1][0]["content"]
    assert "reviewed" in provider.sent[2][-1]["content"]
    store.db.close()
