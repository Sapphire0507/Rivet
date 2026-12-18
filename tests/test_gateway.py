import json

import httpx
import pytest

from rivet.config import Profile, load
from rivet.gateway import Failure, Gateway


def gateway(reply: httpx.Response | Exception) -> Gateway:
    def handler(r: httpx.Request) -> httpx.Response:
        if isinstance(reply, Exception):
            raise reply
        return reply

    return Gateway(
        load().providers["local"], Profile(model_id="x"), httpx.MockTransport(handler)
    )


@pytest.mark.parametrize(
    "item,reason",
    [
        (401, "authentication"),
        (429, "rate"),
        (500, "HTTP"),
        (200, "malformed"),
        (httpx.ConnectError("secret"), "connection"),
        (httpx.ReadTimeout("secret"), "timeout"),
    ],
)
async def test_errors(item: int | Exception, reason: str) -> None:
    with pytest.raises(Failure, match=reason):
        await gateway(
            httpx.Response(item, text="secret") if isinstance(item, int) else item
        ).chat([], [])


async def test_stream() -> None:
    line = 'data: {"choices":[{"delta":{"content":"hi"},"finish_reason":"stop"}]}\n'
    with pytest.raises(Failure, match="interrupted"):
        await gateway(httpx.Response(200, text=line)).chat([], [], print)
    assert (
        await gateway(httpx.Response(200, text=line + "data: [DONE]\n")).chat(
            [], [], print
        )
    ).text == "hi"


async def test_groq(monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = load()
    monkeypatch.setenv("GROQ_API_KEY", "fixture")

    def handler(r: httpx.Request) -> httpx.Response:
        assert r.headers["authorization"] == "Bearer fixture"
        assert json.loads(r.content)["reasoning_effort"] == "low"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {"role": "assistant", "content": "ok"},
                        "finish_reason": "stop",
                    }
                ]
            },
        )

    assert (
        await Gateway(
            cfg.providers["groq"], cfg.models["oss20"], httpx.MockTransport(handler)
        ).chat([], [])
    ).text == "ok"


@pytest.mark.parametrize(
    "provider,model,key,off,on",
    [
        ("ollama", "gemma4:e2b-it-qat", "think", False, True),
        ("ollama", "qwen3:0.6b", "think", False, True),
        ("groq", "openai/gpt-oss-120b", "reasoning_effort", "low", "medium"),
        ("groq", "qwen/qwen3.8-27b", "reasoning_effort", "none", "medium"),
        ("gemini", "models/gemma-4-31b-it", "extra_body", "minimal", "high"),
        ("ollama", "gemma2:2b", "think", None, None),
    ],
)
async def test_desktop_reasoning(provider, model, key, off, on, monkeypatch):
    profile = Profile(provider=provider, model_id=model)
    gateway = Gateway(load().providers[provider], profile)

    class Captured(Exception):
        pass

    async def capture(path, payload, emit):
        raise Captured(payload)

    monkeypatch.setattr(gateway, "request", capture)
    for enabled, expected in [(False, off), (True, on)]:
        gateway.set_reasoning(enabled)
        with pytest.raises(Captured) as exc:
            await gateway.chat([{"role": "user", "content": "hello"}], [])
        payload = exc.value.args[0]
        actual = payload.get(key)
        if key == "extra_body":
            assert "reasoning_effort" not in payload
            actual = actual["google"]["thinking_config"]["thinking_level"]
        assert actual == expected
        assert profile.reasoning is None
