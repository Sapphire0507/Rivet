import json

import httpx
import pytest

from rivet.config import Endpoint, Profile, load
from rivet.gateway import Failure, Gateway
from rivet.text_tools import encode


@pytest.mark.parametrize(
    "url", ["http://remote/v1", "https://key@localhost", "https://localhost/?token=x"]
)
def test_restricted_url(url: str) -> None:
    with pytest.raises(ValueError):
        Endpoint(base_url=url)


async def test_text_mode() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "tools" not in json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "role": "assistant",
                            "content": 'CALL {"name":"list_files","arguments":{}}',
                        },
                    }
                ]
            },
        )

    client = Gateway(
        load().providers["local"],
        Profile(model_id="test", tools=False),
        httpx.MockTransport(handler),
    )
    reply = await client.chat([], [{"name": "list_files"}])
    assert reply.calls[0]["function"]["name"] == "list_files"
    assert encode([reply.message()], [])[-1]["content"].startswith("CALL ")


async def test_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    cfg = load()
    with pytest.raises(Failure, match="missing"):
        await Gateway(cfg.providers["groq"], cfg.models["oss120"]).models()


async def test_fragmented_call() -> None:
    lines = []
    for delta, finish in [
        (
            {
                "index": 0,
                "id": "a",
                "function": {"name": "read_file", "arguments": "{"},
            },
            None,
        ),
        ({"index": 0, "function": {"arguments": "}"}}, "tool_calls"),
    ]:
        lines.append(
            "data: "
            + json.dumps(
                {
                    "choices": [
                        {"delta": {"tool_calls": [delta]}, "finish_reason": finish}
                    ]
                }
            )
        )
    body = "\n".join([*lines, "data: [DONE]"])
    client = Gateway(
        load().providers["local"],
        Profile(model_id="test"),
        httpx.MockTransport(lambda _: httpx.Response(200, text=body)),
    )
    reply = await client.chat([], [], print)
    assert reply.calls[0]["function"]["arguments"] == "{}"
