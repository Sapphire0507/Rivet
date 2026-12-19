import os
import sys
from pathlib import Path

import httpx
import pytest

from rivet.config import load
from rivet.console import session
from rivet.discovery import add_key, availability
from rivet.gateway import Failure, Gateway


async def test_refresh_native(monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = load()
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    rows = [{"name": "qwen3:0.6b"}, {"name": "org/new:latest"}, {"name": "bad\nname"}]

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.url.host == "127.0.0.1"
        if req.url.path == "/api/tags":
            return httpx.Response(200, json={"models": rows})
        return httpx.Response(200, json={"data": [{"id": "org/new:latest"}]})

    def client(alias: str) -> Gateway:
        m = cfg.models[alias]
        return Gateway(cfg.providers[m.provider], m, httpx.MockTransport(handler))

    before = set(cfg.models)
    statuses = await availability(cfg, client)
    name = "ollama:org/new:latest"
    assert set(cfg.models) - before == {name}
    assert statuses[name] == "available" and statuses["oss20"] == "key required"
    assert cfg.models[name].context == 4096 and cfg.models[name].structured
    rows.clear()
    assert (await availability(cfg, client, active=name))[name] == "not listed"
    assert name not in await availability(cfg, client)
    assert set(cfg.models) == before


async def test_key_flow(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    cfg = load()
    cfg.session.database = str(tmp_path / "history.sqlite")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "old-test")
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)

    def handler(req: httpx.Request) -> httpx.Response:
        if req.url.host == "127.0.0.1":
            return httpx.Response(200, json={"models": [], "data": []})
        assert req.url.path == "/openai/v1/models"
        if req.headers["Authorization"] != "Bearer good-test":
            return httpx.Response(401, json={})
        return httpx.Response(
            200,
            json={
                "data": [
                    {"id": "org/chat", "context_window": 8192},
                    {"id": "retired", "active": False},
                    {"id": "good-test"},
                ]
            },
        )

    def client(alias: str) -> Gateway:
        m = cfg.models[alias]
        return Gateway(cfg.providers[m.provider], m, httpx.MockTransport(handler))

    monkeypatch.setattr("getpass.getpass", lambda _: "bad-test")
    with pytest.raises(Failure, match="denied"):
        await add_key(cfg, "groq", client)
    assert os.environ["GROQ_API_KEY"] == "old-test"
    monkeypatch.setattr("getpass.getpass", lambda _: "good-test")
    prompts = iter(["/key groq", "/model groq:org/chat", "/quit"])
    monkeypatch.setattr("builtins.input", lambda _: next(prompts))
    output: list[str] = []
    await session("interactive", None, None, cfg, "smoke", client, output.append)
    text = "".join(output)
    assert "New session · org/chat" in text
    assert "good-test" not in text + cfg.model_dump_json()
    assert "retired" not in text
    assert cfg.models["groq:org/chat"].context == 8192
    assert os.environ["GROQ_API_KEY"] == "good-test"


async def test_ai_studio(monkeypatch: pytest.MonkeyPatch) -> None:
    import json

    cfg = load()
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "old")
    monkeypatch.setattr("getpass.getpass", lambda _: "mock-ai-studio")

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.headers["Authorization"] == "Bearer mock-ai-studio"
        assert req.url.host == "generativelanguage.googleapis.com"
        if req.method == "GET":
            if req.url.path.startswith("/v1beta/openai/models/"):
                if req.url.path.endswith("/gemma-4-31b-it"):
                    return httpx.Response(200, json={"id": "models/gemma-4-31b-it"})
                return httpx.Response(404)
            assert req.url.path == "/v1beta/openai/models"
            return httpx.Response(200, json={"data": [{"id": "gemini-test"}]})
        assert req.url.path == "/v1beta/openai/chat/completions"
        assert json.loads(req.content)["model"] == "gemini-test"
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

    original = Gateway.client

    def client(self: Gateway) -> httpx.AsyncClient:
        self.transport = httpx.MockTransport(handler)
        return original(self)

    monkeypatch.setattr(Gateway, "client", client)
    from rivet.cli import select

    cfg.providers = {"gemini": cfg.providers["gemini"]}
    cfg.models = {}

    def provider(alias: str) -> Gateway:
        return select(cfg, alias)

    rows = await add_key(cfg, "gemini", provider)
    statuses = await availability(cfg, provider, verified={"gemini": rows})
    assert cfg.resolve("g4-31b") == "gemini:models/gemma-4-31b-it"
    assert "g4-26b" not in cfg.visible()
    assert "g4-31b" in cfg._discovery_notes["gemini"]
    assert statuses["gemini:gemini-test"] == "available"
    reply = await provider("gemini:gemini-test").chat(
        [{"role": "user", "content": "Hi"}], []
    )
    assert reply.text == "OK"


async def test_free_picker(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    cfg = load()
    cfg.session.database = str(tmp_path / "db")
    catalogs = {
        "gemini": {
            mid: {}
            for mid in (
                "models/gemma-4-26b-a4b-it",
                "models/gemma-4-31b-it",
                "models/gemini-pro",
                "models/gemma-4-31b-it-paid",
            )
        },
        "groq": {"openai/gpt-oss-120b": {}},
        "ollama": {
            "x/new:latest": {},
            "y/new:latest": {},
            "qwen3:0.6b": {},
            "remote": {"remote_host": "example"},
            "large:cloud": {},
        },
    }
    from rivet.cli import select

    def provider(name: str) -> Gateway:
        return select(cfg, name)

    await availability(cfg, provider, verified=catalogs)
    assert len(cfg.visible()) == 5
    assert cfg.resolve("g4-26b") == "gemini:models/gemma-4-26b-a4b-it"
    assert cfg.resolve("g4-31b") == "gemini:models/gemma-4-31b-it"
    assert cfg.resolve("new") == "ollama:x/new:latest"
    assert "ollama:y/new:latest" in cfg.visible().values()
    assert "smoke" in cfg.visible()
    prompts = iter(["/model g4-31b", "/quit"])
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda _: next(prompts))
    output: list[str] = []
    await session(
        "interactive",
        None,
        None,
        cfg,
        "g4-26b",
        provider,
        output.append,
        verified=catalogs,
    )
    assert "New session · models/gemma-4-31b-it" in "".join(output)


async def test_short_cli(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from argparse import Namespace

    from rivet import cli
    from rivet.gateway import Data

    monkeypatch.setattr(cli, "HOME", tmp_path)
    monkeypatch.setenv("GEMINI_API_KEY", "mock")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    async def models(self: Gateway) -> list[Data]:
        if self.endpoint.api_key_env == "GEMINI_API_KEY":
            return [{"id": "models/gemma-4-31b-it"}, {"id": "gemini-pro"}]
        return []

    monkeypatch.setattr(Gateway, "models", models)
    args = Namespace(
        command="models", model="g4-31b", task="list", value=None, key=None, config=None
    )
    await cli.execute(args)
    text = capsys.readouterr().out
    assert "* g4-31b" in text and "gemini-pro" not in text
    args.task = "use"
    args.value = "g4-31b"
    await cli.execute(args)
    assert (tmp_path / "selected").read_text() == "gemini:models/gemma-4-31b-it"


async def test_gemini_key_with_local_models(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from rivet.cli import select

    cfg = load()
    cfg.session.database = str(tmp_path / "db")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr("getpass.getpass", lambda _: "test-key")
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.method == "GET"
        if req.url.host == "127.0.0.1":
            return httpx.Response(200, json={"models": [{"name": "qwen3:0.6b"}]})
        assert req.headers["authorization"] == "Bearer test-key"
        if req.url.path.endswith("/models"):
            return httpx.Response(200, json={"data": [{"id": "models/gemini-pro"}]})
        return httpx.Response(200, json={"id": "models/" + req.url.path.split("/")[-1]})

    original = Gateway.client

    def client(self: Gateway) -> httpx.AsyncClient:
        self.transport = httpx.MockTransport(handler)
        return original(self)

    monkeypatch.setattr(Gateway, "client", client)
    prompts = iter(["/key gemini", "/models", "/model g4-26b", "/quit"])
    monkeypatch.setattr("builtins.input", lambda _: next(prompts))
    output: list[str] = []
    await session(
        "interactive", None, None, cfg, "smoke", lambda n: select(cfg, n), output.append
    )
    text = "".join(output)
    assert text.count("Free profiles available") == 2
    assert "New session · models/gemma-4-26b-a4b-it" in text
    assert "g4-31b" in text and "gemini-pro" not in text


@pytest.fixture(autouse=True)
def isolate_desktop(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("rivet.credentials.restore", lambda _: None)
    monkeypatch.setattr("rivet.credentials.persist", lambda *_: "test")


async def test_freeai_catalog_and_completion(monkeypatch):
    import json

    from rivet.discovery import validate_key

    cfg = load(Path(__file__).parents[1] / "rivet/default.toml")
    monkeypatch.delenv("FREEAI_API_KEY", raising=False)
    original = Gateway.client

    def handler(req):
        assert req.headers["Authorization"] == "Bearer fixture-freeai"
        if str(req.url) == "https://www.freeai.com/api/v1/models":
            return httpx.Response(
                200,
                json={
                    "data": [
                        dict(id="auto/coding:free", free=True, context_length=8192),
                        dict(id="org/coder", free=True),
                        dict(id="paid:free", free=False),
                        dict(id="unknown"),
                    ]
                },
            )
        assert str(req.url) == "https://www.freeai.com/api/v1/chat/completions"
        body = json.loads(req.content)
        assert body["model"] == "auto/coding:free" and body["tools"]
        return httpx.Response(
            200,
            json=dict(
                model="actual/coder",
                choices=[
                    dict(
                        finish_reason="tool_calls",
                        message=dict(
                            role="assistant",
                            content=None,
                            tool_calls=[
                                dict(
                                    id="1",
                                    type="function",
                                    function=dict(name="list_files", arguments="{}"),
                                )
                            ],
                        ),
                    )
                ],
            ),
        )

    def mock_client(self):
        self.transport = httpx.MockTransport(handler)
        return original(self)

    monkeypatch.setattr(Gateway, "client", mock_client)

    def provider(alias):
        model = cfg.models[alias]
        return Gateway(cfg.providers[model.provider], model)

    rows = await validate_key(cfg, "freeai", provider, "fixture-freeai")
    await availability(
        cfg,
        provider,
        verified={name: rows if name == "freeai" else {} for name in cfg.providers},
    )
    assert set(cfg.visible()) == {"fa-coding", "coder"}
    client = provider(cfg.resolve("fa-coding"))
    assert client.model.context == 8192
    reply = await client.chat(
        [dict(role="user", content="List files")],
        [
            dict(
                type="function",
                function=dict(name="list_files", parameters={"type": "object"}),
            )
        ],
    )
    assert (
        reply.metadata["model"] == "actual/coder"
        and reply.calls[0]["function"]["name"] == "list_files"
    )
