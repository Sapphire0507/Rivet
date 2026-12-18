import asyncio
import json
import threading
from pathlib import Path

import pytest

from rivet import desktop
from rivet.agent import State
from rivet.gateway import Failure
from rivet.memory import Store
from rivet.workspace import Root


async def test_workspace_and_history(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("RIVET_WORKSPACE", str(tmp_path))
    monkeypatch.setenv("GEMINI_API_KEY", "private-test-value")
    bridge = desktop.Bridge()
    store = Store(tmp_path / ".history", Root(tmp_path, bridge.cfg))
    try:
        s = State("Create a file", "smoke")
        s.events = [
            {"usage": {"prompt_tokens": 4, "completion_tokens": 8, "total_tokens": 12}},
            {"tool": "read_file"},
        ]
        s.messages = [{"role": "tool", "content": "private tool output"}]
        store.save(s)
        store.save(State("Other", "smoke"))
        home = await bridge.execute({"action": "home"}, store)
        assert home["path"] == str(tmp_path)
        assert {r["tokens"] for r in home["sessions"]} == {12, None}
        assert "private-test-value" not in json.dumps(home)
        detail = await bridge.execute({"action": "session", "id": s.id}, store)
        assert "private tool output" not in json.dumps(detail)
        with pytest.raises(Failure):
            await bridge.execute(
                {"action": "run", "id": s.id, "model": "lfm17", "prompt": "continue"},
                store,
            )
        with pytest.raises(Failure):
            await bridge.execute({"action": "arbitrary"}, store)
    finally:
        store.db.close()


async def test_inspection_denies_traversal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = []

    def record(kind: str, **data: object) -> None:
        rows.append((kind, data))

    monkeypatch.setattr(desktop, "send", record)
    bridge = desktop.Bridge()
    (tmp_path / ".env").write_text("sensitive")
    (tmp_path / "file").write_text("safe")
    for name in ["../secret", ".env", "file"]:
        bridge.inspect({"action": "read", "request": "id", "path": name}, tmp_path)
    assert [kind for kind, _ in rows] == ["error", "error", "result"]
    assert rows[-1][1]["data"] == "safe" and "sensitive" not in str(rows)


async def test_stop_while_awaiting_permission(monkeypatch: pytest.MonkeyPatch) -> None:
    opened = threading.Event()

    def record(kind: str, **data: object) -> None:
        assert kind == "approval" and data["token"]
        opened.set()

    monkeypatch.setattr(desktop, "send", record)
    bridge = desktop.Bridge()
    pending = asyncio.create_task(
        asyncio.to_thread(bridge.approve, "modify", "write_file", {})
    )
    assert await asyncio.to_thread(opened.wait, 2)
    bridge.interrupt()
    assert not await asyncio.wait_for(pending, 2)


async def test_model_discovery_never_opens_wallet(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from argparse import Namespace

    from rivet import cli

    async def offline(*args: object, **kwargs: object) -> dict[str, str]:
        return {}

    def unexpected(*args: object) -> None:
        pytest.fail("unexpected wallet access")

    monkeypatch.setattr(desktop.credentials, "vault", unexpected)
    monkeypatch.setattr(desktop.credentials, "restore", unexpected)
    monkeypatch.setattr(desktop, "availability", offline)
    monkeypatch.setattr(cli, "availability", offline)
    bridge = desktop.Bridge()
    for _ in range(2):
        await bridge.models({"action": "models"})
    await cli.execute(
        Namespace(command="models", task="list", key=None, config=None, model=None)
    )


async def test_auto_edits_do_not_authorize_other_actions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bridge = desktop.Bridge()
    bridge.auto_edits = True
    decisions = []

    def reject(kind: str, **data: object) -> None:
        decisions.append(data["name"])
        assert bridge.pending
        bridge.pending[1].set()

    monkeypatch.setattr(desktop, "send", reject)
    assert bridge.approve("modify", "batch_edit", {})
    for level, name in [
        ("modify", "move_file"),
        ("destructive", "delete_file"),
        ("network", "web_search"),
        ("command", "run_command"),
    ]:
        assert not bridge.approve(level, name, {})
    assert decisions == ["move_file", "delete_file", "web_search", "run_command"]
    bridge.auto_edits = False
    assert not bridge.approve("modify", "write_file", {})
