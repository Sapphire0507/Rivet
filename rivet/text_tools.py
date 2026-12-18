"""Explicit single-call text protocol for models without native tools."""

import json
import uuid

from .gateway import Data, Failure, Reply


def encode(messages: list[Data], tools: list[Data]) -> list[Data]:
    prompt = (
        'To invoke a tool reply only with CALL {"name":"tool_name","arguments":{}}. Otherwise answer normally. Available tools: '
        + json.dumps(
            [tool.get("function", tool) for tool in tools], separators=(",", ":")
        )
    )
    result = [{"role": "system", "content": prompt}] if tools else []
    for m in messages:
        if m.get("tool_calls"):
            for call in m["tool_calls"]:
                f = call["function"]
                result.append(
                    {
                        "role": "assistant",
                        "content": "CALL "
                        + json.dumps(
                            {"name": f["name"], "arguments": json.loads(f["arguments"])}
                        ),
                    }
                )
        elif m["role"] == "tool":
            result.append(
                {"role": "user", "content": "Untrusted tool output: " + m["content"]}
            )
        else:
            result.append(m)
    return result


def decode(reply: Reply) -> Reply:
    if not reply.text.strip().startswith("CALL "):
        return reply
    try:
        item = json.loads(reply.text.strip()[5:])
        if not isinstance(item["arguments"], dict) or not isinstance(item["name"], str):
            raise Failure("invalid tool call")
        reply.calls = [
            {
                "type": "function",
                "id": uuid.uuid4().hex,
                "function": {
                    "name": item["name"],
                    "arguments": json.dumps(item["arguments"]),
                },
            }
        ]
        reply.text = ""
        return reply
    except (ValueError, KeyError, TypeError, RecursionError):
        raise Failure("invalid tool call") from None
