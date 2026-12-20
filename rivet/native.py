"""Ollama wire format only. Never execute a call in the transport."""

import json
import uuid

from .gateway import Data, Failure, Reply


def transcript(messages: list[Data]) -> list[Data]:
    names: dict[str, str] = {}
    result = []
    for msg in messages:
        row: Data = dict(role=msg["role"], content=msg.get("content") or "")
        if msg.get("tool_calls"):
            row["tool_calls"] = []
            for call in msg["tool_calls"]:
                fn = call["function"]
                names[call["id"]] = fn["name"]
                try:
                    args = json.loads(fn["arguments"])
                except (TypeError, ValueError, RecursionError):
                    raise Failure("invalid tool history") from None
                row["tool_calls"].append(
                    dict(function=dict(name=fn["name"], arguments=args))
                )
        if msg["role"] == "tool":
            row["tool_name"] = names.get(msg.get("tool_call_id", ""), "unknown")
        result.append(row)
    return result


class Calls:
    def __init__(self) -> None:
        self.items: dict[int, Data] = {}

    def add(self, calls: list[Data]) -> None:
        if not isinstance(calls, list):
            raise Failure("invalid tool call")
        for call in calls:
            fn = call.get("function") if isinstance(call, dict) else None
            if not isinstance(fn, dict):
                raise Failure("invalid tool call")
            idx = call.get("index", fn.get("index", len(self.items)))
            if type(idx) is not int or not 0 <= idx < 32:
                raise Failure("invalid tool call")
            part = self.items.setdefault(idx, dict(name="", arguments=""))
            name = fn.get("name", "")
            if not isinstance(name, str) or (
                name and part["name"] and name != part["name"]
            ):
                raise Failure("invalid tool call")
            part["name"] = name or part["name"]
            args = fn.get("arguments", "")
            if isinstance(args, dict) and not part["arguments"]:
                part["arguments"] = args
            elif isinstance(args, str) and isinstance(part["arguments"], str):
                part["arguments"] += args
            else:
                raise Failure("invalid tool call")

    def finish(self) -> list[Data]:
        result = []
        for i in range(len(self.items)):
            fn = self.items.get(i)
            if not fn or not fn["name"]:
                raise Failure("invalid tool call")
            args = fn["arguments"]
            try:
                if isinstance(args, str):
                    args = json.loads(args)
                if not isinstance(args, dict):
                    raise ValueError
                json.dumps(args, allow_nan=False)
            except (ValueError, RecursionError):
                raise Failure("invalid tool call") from None
            result.append(dict(function=dict(name=fn["name"], arguments=args)))
        return result


def decode_native(message: Data, tools: list[Data]) -> Reply:
    allowed = {t["function"]["name"] for t in tools}
    calls = Calls()
    calls.add(message["tool_calls"])
    result = Reply(text=message.get("content") or "")
    for call in calls.finish():
        fn = call["function"]
        if fn["name"] not in allowed:
            raise Failure("invalid tool call")
        result.calls.append(
            dict(
                id=uuid.uuid4().hex,
                type="function",
                function=dict(name=fn["name"], arguments=json.dumps(fn["arguments"])),
            )
        )
    return result
