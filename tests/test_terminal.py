import sys
from pathlib import Path

import pytest
from test_agent import Script

from rivet.config import load
from rivet.console import session
from rivet.gateway import Failure, Reply


async def test_prompt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    cfg = load()
    cfg.session.database = str(tmp_path / "test.sqlite")
    script = Script(Failure("timeout"), Reply("Hi there"))
    prompts = iter(["/models", "/model smoke", "hello", "retry", "/quit"])
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda _: next(prompts))
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    monkeypatch.setenv("TERM", "xterm")
    out: list[str] = []
    await session(
        "interactive", None, None, cfg, "local4", lambda _: script, out.append
    )
    text = "".join(out)
    assert "qwen3:0.6b" in text and "timeout" in text and "Rivet › Hi there" in text
    err = capsys.readouterr().err
    assert err.count("Thinking") == 2 and err.count("\033[2K") == 2


async def test_missing_model_and_paste(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json

    import httpx

    from rivet.gateway import Gateway

    cfg = load()
    cfg.session.database = str(tmp_path / "test.sqlite")
    sent = []

    def handler(req: httpx.Request) -> httpx.Response:
        if req.method == "GET":
            return httpx.Response(200, json={"data": [{"id": "qwen3:0.6b"}]})
        sent.append(json.loads(req.content))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {"role": "assistant", "content": "OK"},
                        "finish_reason": "stop",
                    }
                ]
            },
        )

    def client(alias: str) -> Gateway:
        return Gateway(
            cfg.providers["local"], cfg.models[alias], httpx.MockTransport(handler)
        )

    prompts = iter(
        [
            "/models",
            "/model small",
            "blocked",
            "/model smoke",
            "/paste",
            "first",
            "",
            "second",
            "/end",
            "/quit",
        ]
    )
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda _: next(prompts))
    out: list[str] = []
    await session("interactive", None, None, cfg, "local4", client, out.append)
    assert "gemma2:2b is not listed" in "".join(out)
    assert len(sent) == 1 and sent[0]["model"] == "qwen3:0.6b"
    assert "first\n\nsecond" in sent[0]["messages"][1]["content"]


async def test_bracketed_paste() -> None:
    from prompt_toolkit import PromptSession
    from prompt_toolkit.input import create_pipe_input
    from prompt_toolkit.output import DummyOutput

    with create_pipe_input() as pipe:
        prompt: PromptSession[str] = PromptSession(input=pipe, output=DummyOutput())
        pipe.send_text("\x1b[200~first\n\nsecond\x1b[201~\r")
        assert await prompt.prompt_async("You › ") == "first\n\nsecond"


def test_spacing(capsys: pytest.CaptureFixture[str]) -> None:
    from rivet.cli import show

    show("5\u00a0KB 2\u202fB depth\u20092\x1b")
    assert capsys.readouterr().out == "5 KB 2 B depth 2�"
