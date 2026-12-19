import asyncio
import json
import os
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

import httpx

from .config import Endpoint, Profile, Settings
from .privacy import clean_record

type Data = dict[str, Any]


class Failure(Exception):
    usage: Data | None = None


class ServiceUnavailable(Failure):
    def __init__(self, status: int, header: str = ""):
        self.header = header
        self.status = status
        super().__init__(f"HTTP {status} · provider temporarily unavailable")


class RateLimited(Failure):
    def __init__(self, header: str = ""):
        self.header = header
        super().__init__(
            "rate limited"
            + (
                f" retry after {header}s"
                if header.isdecimal() and len(header) < 9
                else ""
            )
        )


@dataclass
class Reply:
    text: str = ""
    calls: list[Data] = field(default_factory=list)
    usage: Data = field(default_factory=dict)
    metadata: Data = field(default_factory=dict)

    def message(self) -> Data:
        return {
            "role": "assistant",
            "content": self.text or None,
            **({"tool_calls": self.calls} if self.calls else {}),
        }


class Provider(Protocol):
    async def chat(
        self,
        messages: list[Data],
        tools: list[Data],
        emit: Callable[[str], None] | None = None,
    ) -> Reply: ...


class Gateway:
    def __init__(
        self,
        endpoint: Endpoint,
        model: Profile,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.endpoint = endpoint
        self.model = model
        self.transport = transport
        self.settings: Settings | None = None

    @property
    def reasoning_control(self) -> str | None:
        name = self.model.model_id.lower().split("/")[-1]
        native = self.endpoint.type == "ollama"
        if name.startswith("gpt-oss") and (native or self.model.provider == "groq"):
            return "effort"
        if native and name.startswith(
            ("qwen3:", "qwen3.5:", "gemma4:", "deepseek-r1:")
        ):
            return "toggle"
        if self.model.provider == "groq" and name.startswith("qwen3"):
            return "toggle"
        if self.model.provider == "gemini" and name.startswith("gemma-4-"):
            return "gemma"
        return None

    def set_reasoning(self, enabled: bool) -> None:
        mode = self.reasoning_control
        if mode is None:
            return
        if mode == "effort":
            effort = "medium" if enabled else "low"
        elif mode == "gemma":
            effort = "high" if enabled else "none"
        elif self.model.model_id.startswith("qwen/qwen3.8"):
            effort = "medium" if enabled else "none"
        else:
            effort = "default" if enabled else "none"
        self.model = self.model.model_copy(update={"reasoning": effort})

    def client(self) -> httpx.AsyncClient:
        headers = {}
        if name := self.endpoint.api_key_env:
            key = os.getenv(name) or self.endpoint._saved_key or ""
            if not key or not all(32 < ord(c) < 127 for c in key):
                raise Failure("missing or invalid key in " + name)
            headers["Authorization"] = "Bearer " + key
        return httpx.AsyncClient(
            base_url=self.endpoint.base_url.rstrip("/") + "/",
            headers=headers,
            timeout=self.endpoint.timeout,
            trust_env=False,
            transport=self.transport,
        )

    async def request(
        self,
        path: str,
        payload: Data | None = None,
        emit: Callable[[str], None] | None = None,
    ) -> Data:
        try:
            async with (
                asyncio.timeout(self.endpoint.timeout),
                self.client() as client,
                client.stream(
                    "GET" if payload is None else "POST", path, json=payload
                ) as response,
            ):
                code = response.status_code
                if code in (401, 403):
                    raise Failure("authentication or access denied")
                if code == 429:
                    raise RateLimited(response.headers.get("retry-after", "").strip())
                if code in {502, 503, 504}:
                    raise ServiceUnavailable(
                        code, response.headers.get("retry-after", "").strip()
                    )
                if code != 200:
                    raise Failure(f"HTTP {code}")
                body = bytearray()
                if emit:
                    if self.endpoint.type == "ollama":
                        from .ollama import stream

                        return await stream(response, emit)
                    return await events(response, emit)
                async for chunk in response.aiter_bytes():
                    body.extend(chunk)
                    if len(body) > 4194304:
                        raise Failure("reply too large")
                result = json.loads(body)
                if not isinstance(result, dict):
                    raise Failure("invalid response")
                return result
        except (TimeoutError, httpx.TimeoutException):
            raise Failure("timeout") from None
        except httpx.TransportError:
            raise Failure("connection failed or interrupted") from None
        except (
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
            RecursionError,
            httpx.HTTPError,
        ):
            raise Failure("malformed response") from None

    async def models(self) -> list[Data]:
        if self.endpoint.type == "ollama":
            rows = (await self.request("tags")).get("models")
            if not isinstance(rows, list) or not all(
                isinstance(r, dict) and isinstance(r.get("name"), str) for r in rows
            ):
                raise Failure("invalid model list")
            return [
                {
                    "id": row["name"],
                    **{
                        k: row[k] for k in ("remote_model", "remote_host") if row.get(k)
                    },
                }
                for row in rows
            ]
        rows = (await self.request("models")).get("data")
        if not isinstance(rows, list) or not all(
            isinstance(r, dict) and isinstance(r.get("id"), str) for r in rows
        ):
            raise Failure("invalid model list")
        return rows

    async def chat(
        self,
        messages: list[Data],
        tools: list[Data],
        emit: Callable[[str], None] | None = None,
    ) -> Reply:
        m = self.model
        if self.settings is not None:
            messages = clean_record(messages, self.settings)
        if self.endpoint.type == "ollama":
            from .ollama import chat

            if emit and not m.streaming:
                raise Failure("streaming disabled")
            return await chat(self, messages, tools, emit)
        textual = bool(tools) and not m.tools
        if textual or (not m.tools and any(msg.get("tool_calls") for msg in messages)):
            from .text_tools import encode

            messages = encode(messages, tools)
            tools = []
        if emit and not m.streaming:
            raise Failure("streaming disabled")
        payload: Data = {
            "model": m.model_id,
            "messages": messages,
            "stream": bool(emit),
            "max_completion_tokens": m.output,
        }
        if tools:
            payload["tools"] = tools
        if self.reasoning_control == "gemma" and m.reasoning in ("none", "high"):
            level = "minimal" if m.reasoning == "none" else "high"
            payload["extra_body"] = {
                "google": {"thinking_config": {"thinking_level": level}}
            }
        elif m.reasoning:
            payload["reasoning_effort"] = m.reasoning
        start = time.monotonic()
        data = await self.request("chat/completions", payload, emit)
        try:
            (choice,) = data["choices"]
            msg = choice["message"]
            calls = [] if msg.get("tool_calls") is None else msg["tool_calls"]
            text = "" if msg.get("content") is None else msg["content"]
            if (
                msg.get("role") != "assistant"
                or msg.get("function_call")
                or not isinstance(text, str)
                or not isinstance(calls, list)
                or not (text.strip() or calls)
            ):
                raise Failure("empty or invalid message")
            if choice["finish_reason"] != ("tool_calls" if calls else "stop"):
                raise Failure("incomplete generation")
            ids: set[str] = set()
            for c in calls:
                f = c["function"]
                if (
                    c["type"] != "function"
                    or not all(
                        isinstance(v, str) and v
                        for v in (c["id"], f["name"], f["arguments"])
                    )
                    or c["id"] in ids
                ):
                    raise Failure("invalid tool call")
                ids.add(c["id"])
            usage = data.get("usage") or {}
            if not isinstance(usage, dict):
                raise Failure("invalid usage")
            reply = Reply(
                text,
                calls,
                usage,
                {
                    "seconds": time.monotonic() - start,
                    "model": data.get("model"),
                    "reasoning": msg.get("reasoning"),
                    "ttft": data.get("ttft"),
                },
            )
            if textual:
                from .text_tools import decode

                return decode(reply)
            return reply
        except (ValueError, KeyError, TypeError, AttributeError):
            raise Failure("malformed completion") from None


async def events(response: httpx.Response, emit: Callable[[str], None]) -> Data:
    start = time.monotonic()
    data: Data = {}
    msg: Data = {"role": "assistant", "content": "", "reasoning": ""}
    parts: dict[int, Data] = {}
    finish = None
    size = 0
    async for line in response.aiter_lines():
        size += len(line)
        if size > 4194304:
            raise Failure("stream too large")
        if not line.startswith("data:"):
            continue
        raw = line[5:].strip()
        if raw == "[DONE]":
            msg["tool_calls"] = list(parts.values())
            return dict(data, choices=[{"message": msg, "finish_reason": finish}])
        packet = json.loads(raw)
        if packet.get("error"):
            raise Failure("stream error")
        for key in ("usage", "model"):
            if packet.get(key):
                data[key] = packet[key]
        for choice in packet["choices"]:
            if choice.get("index", 0) != 0:
                raise Failure("multiple choices")
            delta = choice["delta"]
            finish = choice.get("finish_reason") or finish
            if content := delta.get("content"):
                msg["content"] += content
                data.setdefault("ttft", time.monotonic() - start)
                emit(content)
            msg["reasoning"] += delta.get("reasoning") or ""
            for call in delta.get("tool_calls") or []:
                part = parts.setdefault(
                    call["index"],
                    {
                        "id": "",
                        "type": "function",
                        "function": {"name": "", "arguments": ""},
                    },
                )
                part["id"] += call.get("id") or ""
                for key in ("name", "arguments"):
                    part["function"][key] += call.get("function", {}).get(key) or ""
    raise Failure("interrupted stream")
