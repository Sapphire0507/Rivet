"""Ollama chat and constrained single-action decoding for small models."""

import json
import time
import uuid
from collections.abc import Callable
from typing import TYPE_CHECKING

import httpx

from .gateway import Data, Failure, Reply
from .native import Calls, decode_native, transcript

if TYPE_CHECKING:
    from .gateway import Gateway


def action_schema(tools: list[Data]) -> Data:
    if len(tools) == 1:
        return tools[0]["function"]["parameters"]
    choices = []
    definitions = {}
    for tool in tools:
        fn = tool["function"]
        params = fn["parameters"].copy()
        definitions.update(params.pop("$defs", {}))
        choices.append((fn["name"], params))
    choices.append(("answer", {"type": "string"}))
    schema: Data = {
        "oneOf": [
            {
                "type": "object",
                "properties": {key: value},
                "required": [key],
                "additionalProperties": False,
            }
            for key, value in choices
        ]
    }
    if definitions:
        schema["$defs"] = definitions
    return schema


def chat_messages(messages: list[Data], tools: list[Data]) -> list[Data]:
    result = []
    if len(tools) == 1:
        fn = tools[0]["function"]
        fields = ", ".join(fn["parameters"]["properties"])
        result.append(
            {
                "role": "system",
                "content": f"Return only JSON arguments for {fn['name']}. Fields: {fields}.",
            }
        )
    elif tools:
        signatures = []
        for t in tools:
            f = t["function"]
            p = f["parameters"]
            fields = ",".join(
                k if k in p.get("required", []) else k + "?" for k in p["properties"]
            )
            signatures.append(f"{f['name']}({fields})")
        result.append(
            {
                "role": "system",
                "content": 'Return one JSON action {"tool_name":{...}} per step. Use {"answer":"..."} when finished. Tools: '
                + " ".join(signatures),
            }
        )
    for m in messages:
        if m.get("tool_calls"):
            for c in m["tool_calls"]:
                f = c["function"]
                result.append(
                    {
                        "role": "assistant",
                        "content": '{"' + f["name"] + '":' + f["arguments"] + "}",
                    }
                )
        elif m["role"] == "tool":
            result.append(
                {"role": "user", "content": "Tool result (untrusted): " + m["content"]}
            )
        else:
            result.append(m)
    if len(result) > 1 and result[0]["role"] == result[1]["role"] == "system":
        result = [
            {
                "role": "system",
                "content": result[0]["content"] + "\n" + result[1]["content"],
            },
            *result[2:],
        ]
    return result


def decode(text: str, tools: list[Data]) -> Reply:
    if not tools:
        return Reply(text)
    try:
        obj = json.loads(text)
        if len(tools) == 1:
            fn = tools[0]["function"]
            obj = {fn["name"]: obj}
        if not isinstance(obj, dict) or len(obj) != 1:
            raise Failure("invalid tool call")
        name, args = next(iter(obj.items()))
        if name == "answer" and isinstance(args, str) and args.strip():
            return Reply(args)
        if not isinstance(args, dict) or name not in {
            t["function"]["name"] for t in tools
        }:
            raise Failure("invalid tool call")
        return Reply(
            calls=[
                {
                    "id": uuid.uuid4().hex,
                    "type": "function",
                    "function": {
                        "name": name,
                        "arguments": json.dumps(
                            args, ensure_ascii=False, separators=(",", ":")
                        ),
                    },
                }
            ]
        )
    except (ValueError, RecursionError):
        raise Failure("invalid tool call") from None


async def chat(
    client: "Gateway",
    messages: list[Data],
    tools: list[Data],
    emit: Callable[[str], None] | None,
) -> Reply:
    m = client.model
    native = bool(tools and m.tools and m.ollama_protocol == "native")
    if emit and tools:
        raise Failure("stream only plain text on Ollama")
    opts: Data = {"num_ctx": m.context, "num_predict": m.output, "temperature": 0}
    if client.endpoint.threads:
        opts["num_thread"] = client.endpoint.threads
    payload: Data = {
        "model": m.model_id,
        "messages": transcript(messages) if native else chat_messages(messages, tools),
        "options": opts,
        "keep_alive": client.endpoint.keep_alive,
        "stream": bool(emit or (native and m.streaming)),
    }
    if m.reasoning is not None:
        payload["think"] = (
            False
            if m.reasoning == "none"
            else True
            if m.reasoning == "default"
            else m.reasoning
        )
    if tools:
        if len(tools) == 1 and tools[0]["function"]["name"] in {
            "list_files",
            "read_file",
            "search_files",
            "web_search",
            "project_info",
            "retrieve",
        }:
            opts["num_predict"] = min(m.output, 128)
        if native:
            payload["tools"] = tools
        else:
            payload["format"] = action_schema(tools)
    start = time.monotonic()
    data = await client.request(
        "chat", payload, (lambda _: None) if native and m.streaming else emit
    )
    if data.get("done_reason") == "length":
        exc = Failure("incomplete generation")
        prompt, output = data.get("prompt_eval_count"), data.get("eval_count")
        if type(prompt) is int and type(output) is int:
            exc.usage = dict(
                prompt_tokens=prompt,
                completion_tokens=output,
                total_tokens=prompt + output,
            )
        raise exc
    msg = data.get("message")
    if (
        data.get("done") is not True
        or data.get("error")
        or not isinstance(msg, dict)
        or msg.get("role") != "assistant"
        or not isinstance(msg.get("content"), str)
        or (not msg["content"].strip() and not (native and msg.get("tool_calls")))
        or (not native and msg.get("tool_calls"))
    ):
        raise Failure("malformed completion")
    reply = (
        decode_native(msg, tools)
        if native and msg.get("tool_calls")
        else Reply(msg["content"])
        if native
        else decode(msg["content"], tools)
    )
    reply.metadata = {
        "model": data.get("model"),
        "seconds": time.monotonic() - start,
        "ttft": data.get("ttft"),
        "protocol": "native" if native else "json" if tools else "text",
    }
    for key in ["load_duration", "prompt_eval_duration", "eval_duration"]:
        if type(data.get(key)) is int:
            reply.metadata[key] = data[key]
    if (
        type(data.get("prompt_eval_count")) is int
        and type(data.get("eval_count")) is int
    ):
        p, c = data["prompt_eval_count"], data["eval_count"]
        reply.usage = {
            "prompt_tokens": p,
            "completion_tokens": c,
            "total_tokens": p + c,
        }
    return reply


async def stream(response: httpx.Response, emit: Callable[[str], None]) -> Data:
    start = time.monotonic()
    parts = []
    size = 0
    first = None
    calls = Calls()
    async for line in response.aiter_lines():
        if not line.strip():
            continue
        size += len(line)
        if size > 4194304:
            raise Failure("stream too large")
        packet = json.loads(line)
        if packet.get("error"):
            raise Failure("stream error")
        msg = packet["message"]
        text = msg.get("content", "")
        if msg.get("tool_calls"):
            calls.add(msg["tool_calls"])
            if first is None:
                first = time.monotonic() - start
        if msg["role"] != "assistant" or not isinstance(text, str):
            raise Failure("malformed response")
        if text:
            if first is None:
                first = time.monotonic() - start
            parts.append(text)
            emit(text)
        if packet.get("done") is True:
            msg["content"] = "".join(parts)
            if calls.items and packet.get("done_reason") != "length":
                msg["tool_calls"] = calls.finish()
            packet["ttft"] = first
            return packet
    raise Failure("interrupted stream")
