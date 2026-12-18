import asyncio
from email.utils import formatdate
from io import StringIO
from pathlib import Path

import httpx
import pytest
from rich.console import Console
from test_agent import Script, agent, calls

from rivet import display
from rivet.config import load
from rivet.gateway import Data, Gateway, RateLimited, Reply
from rivet.memory import Store
from rivet.retry import chat_with_retry, retry_after
from rivet.terminal import countdown

PASS = calls(("run_command", '{"program":"true","verify":true}'))


async def test_rejected_request_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = Script(PASS, RateLimited("3"), Reply("finished"))
    a = agent(tmp_path, script)
    a.state.task = "run tests"
    updates: list[Data] = []
    a.report = updates.append

    async def skip(_: float) -> None:
        pass

    monkeypatch.setattr(asyncio, "sleep", skip)
    assert await a.run() == "finished"
    assert [e["remaining"] for e in updates if "retry" in e] == [3, 2, 1, 0]
    assert script.sent[1] == script.sent[2]
    assert a.state.iterations == 2 and a.state.calls == 1 and len(a.state.checks) == 1
    assert a.state.status == "checks_passed"


async def test_exhausted_after_pass(tmp_path: Path) -> None:
    a = agent(tmp_path, Script(PASS, RateLimited("500")))
    a.state.task = "run tests"
    store = Store(tmp_path / ".state.sqlite", a.tools.root)
    a.save = store.save
    answer = await a.run()
    restored = store.get(a.state.id)
    assert "summary unavailable" in answer and restored.status == "checks_passed"
    assert restored.messages[-1]["content"] == answer
    assert store.sessions()[0][2] == "checks_passed"
    store.db.close()


async def test_no_stale_success(tmp_path: Path) -> None:
    for steps in [
        (PASS, calls(("write_file", '{"path":"a","content":"b"}'))),
        (calls(("run_command", '{"program":"false","verify":true}')),),
        (PASS, calls(("run_command", '{"program":"true"}'))),
    ]:
        a = agent(tmp_path, Script(*steps, RateLimited("999")))
        a.state.task = "create file and run tests"
        with pytest.raises(RateLimited):
            await a.run()
        assert a.state.status != "checks_passed"
    a = agent(tmp_path, Script(RateLimited("999")))
    a.state.checks.append({"status": 0, "timeout": False})
    a.state.messages.append({"role": "user", "content": "other task"})
    with pytest.raises(RateLimited):
        await a.run()


async def test_http_backoff_and_bounds(monkeypatch: pytest.MonkeyPatch) -> None:
    sent = []

    def handle(req: httpx.Request) -> httpx.Response:
        sent.append(req.content)
        return httpx.Response(429)

    cfg = load()
    ep = cfg.providers["local"]
    gateway = Gateway(ep, cfg.models["smoke"], httpx.MockTransport(handle))
    updates: list[Data] = []

    async def skip(_: float) -> None:
        pass

    monkeypatch.setattr(asyncio, "sleep", skip)
    with pytest.raises(RateLimited):
        await chat_with_retry(gateway, ep, [], [], updates.append)
    assert len(sent) == 4 and len(set(sent)) == 1
    assert [e["wait"] for e in updates if not e["remaining"]] == [2, 4, 8]
    ep.rate_wait_seconds = 4
    sent.clear()
    with pytest.raises(RateLimited):
        await chat_with_retry(gateway, ep, [], [], updates.append)
    assert len(sent) == 2


async def test_cancel_retry() -> None:
    script = Script(RateLimited("30"), Reply("unexpected"))
    started = asyncio.Event()
    task = asyncio.create_task(
        chat_with_retry(
            script, load().providers["local"], [], [], lambda e: started.set()
        )
    )
    await asyncio.wait_for(started.wait(), 1)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert len(script.sent) == 1


def test_header(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("time.time", lambda: 1000)
    assert retry_after(formatdate(1013, usegmt=True)) == 13
    assert retry_after("1.1") == 2 and retry_after("0") == 1
    assert retry_after("bad") is None and retry_after("inf") is None


def test_display(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TERM", "xterm-256color")
    cfg = load()
    buf = StringIO()
    out = Console(file=buf, width=76, force_terminal=True, color_system=None)
    monkeypatch.setattr("rivet.terminal.terminal", lambda: out)
    display.welcome(out, "model", "local", tmp_path)
    from rivet.discovery import build_picker

    build_picker(cfg, {"ollama": {"qwen3:0.6b": {}}})
    display.models(out, cfg, "smoke", {"smoke": "available"})
    display.approval(
        out,
        "command",
        "run_command",
        {"program": "pytest", "args": ["-q"], "cwd": "sandbox_demo"},
    )
    for n in [2, 1, 0]:
        countdown({"retry": 1, "limit": 3, "remaining": n, "wait": 2})
    display.answer(out, "**Passed**\n\n```python\nprint(42)\n```")
    text = buf.getvalue()
    for value in [
        "RIVET",
        "smoke",
        "Approval required",
        "sandbox_demo",
        "in 2s",
        "in 1s",
        "Passed",
        "print(42)",
    ]:
        assert value in text


def test_plain_notice(monkeypatch: pytest.MonkeyPatch) -> None:
    buf = StringIO()
    monkeypatch.setattr(
        "rivet.terminal.terminal", lambda: Console(file=buf, force_terminal=False)
    )
    for n in [2, 1, 0]:
        countdown({"retry": 1, "limit": 3, "remaining": n, "wait": 2})
    assert (
        "in 2s" in buf.getvalue()
        and "in 1s" not in buf.getvalue()
        and "\x1b" not in buf.getvalue()
    )


async def test_recover_stream(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request.content)
        if len(seen) == 1:
            return httpx.Response(429, headers={"retry-after": "1"})
        return httpx.Response(
            200,
            text='data: {"choices":[{"delta":{"content":"recovered"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n',
        )

    async def skip(_: float) -> None:
        pass

    monkeypatch.setattr(asyncio, "sleep", skip)
    cfg = load()
    ep = cfg.providers["local"]
    client = Gateway(ep, cfg.models["smoke"], httpx.MockTransport(handle))
    chunks: list[str] = []
    reply = await chat_with_retry(client, ep, [], [], lambda _: None, chunks.append)
    assert chunks == ["recovered"] and reply.text == "recovered" and seen[0] == seen[1]


async def test_legacy_429_read_only(tmp_path: Path) -> None:
    a = agent(tmp_path, Script(PASS, Reply("ok")))
    a.state.task = "run tests"
    await a.run()
    s = a.state
    s.messages.pop()
    s.events.append({"error": "rate limited retry after 1s"})
    s.status = "failed"
    store = Store(tmp_path / ".state.sqlite", a.tools.root)
    store.save(s)
    store.db.execute("UPDATE sessions SET data=json_remove(data,'$.check_start')")
    assert store.sessions()[0][2] == "checks_passed"
    assert store.get(s.id).status == "checks_passed"
    assert store.db.execute(
        "SELECT json_extract(data,'$.status') FROM sessions"
    ).fetchone() == ("failed",)
    store.db.close()


async def test_taskforge_mkdir_then_503(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    a = agent(tmp_path, Script())
    a.state.task = "Build taskforge and run tests"
    seen: list[bytes] = []
    approvals: list[Data] = []

    def approve(level: str, name: str, args: Data) -> bool:
        approvals.append(args)
        return True

    a.tools.approve = approve

    def handle(req: httpx.Request) -> httpx.Response:
        seen.append(req.content)
        if len(seen) == 2:
            return httpx.Response(503, headers={"Retry-After": "3"})
        if len(seen) == 1:
            msg = calls(
                (
                    "run_command",
                    '{"program":"mkdir","args":["mkdir -p taskforge/taskforge taskforge/tests"]}',
                )
            ).message()
            reason = "tool_calls"
        else:
            msg = Reply("done").message()
            reason = "stop"
        return httpx.Response(
            200, json={"choices": [{"message": msg, "finish_reason": reason}]}
        )

    async def skip(_: float) -> None:
        pass

    monkeypatch.setattr(asyncio, "sleep", skip)
    a.provider = Gateway(
        a.cfg.providers["local"], a.cfg.models["local4"], httpx.MockTransport(handle)
    )
    assert await a.run() == "done"
    assert len(approvals) == 1 and approvals[0]["args"] == [
        "-p",
        "taskforge/taskforge",
        "taskforge/tests",
    ]
    assert (tmp_path / "taskforge/taskforge").is_dir()
    assert (tmp_path / "taskforge/tests").is_dir()
    assert len(seen) == 3 and seen[1] == seen[2]
    assert any(e.get("http_status") == 503 and e["wait"] == 3 for e in a.state.events)
    assert a.state.calls == 1


def test_mkdir_argv_boundaries() -> None:
    from rivet.process import normalize_args

    assert normalize_args("mkdir", ['mkdir -p "two words"']) == ["-p", "two words"]
    assert normalize_args("mkdir", ["two words"]) == ["two words"]
    assert normalize_args("echo", ["echo -n hello"]) == ["echo -n hello"]
    with pytest.raises(ValueError):
        normalize_args("mkdir", ["mkdir -p dir && other"])
