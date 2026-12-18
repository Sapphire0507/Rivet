from pathlib import Path

from rivet.agent import State
from rivet.config import load
from rivet.memory import Store, budget
from rivet.workspace import Root


async def test_store(tmp_path: Path) -> None:
    root = Root(tmp_path, load())
    db = Store(tmp_path / ".test.sqlite", root)
    s = State("task", "local4")
    s.messages = [
        {"role": "assistant", "content": "x" * 5000},
        {"role": "user", "content": "recent"},
    ]
    assert budget(s, "sys", [], 500)[-1]["content"] == "recent"
    assert s.summary
    db.save(s)
    assert db.get(s.id) == s
    root.write("one", "needle")
    assert await db.retrieve("needle") == ["one"]
    root.write("one", "none", "needle")
    assert not await db.retrieve("needle")
    assert db.sessions()[0][0] == s.id
    db.db.close()
