"""Model-facing projection. Stored tool results stay intact for audit and resume."""

import json
import re

from .gateway import Data


def excerpt(data: bytes, limit: int, terms: set[bytes]) -> str:
    """Keep the boundaries and one relevant interior excerpt without model calls."""
    marker = """
[output shortened; retrieve again if needed]
"""
    if terms and limit >= 384:
        side = limit // 4
        middle = data[side:-side]
        best = 0
        offset = 0
        start = 0
        for line in middle.splitlines(keepends=True):
            score = len(terms.intersection(re.findall(rb"[a-zA-Z_]\w*", line.lower())))
            if score > best:
                best = score
                start = offset
                if score == len(terms):
                    break
            offset += len(line)
        if best:
            start = max(0, start - limit // 10)
            slices = [data[:side], middle[start : start + limit // 2], data[-side:]]
            return marker.join(part.decode(errors="ignore") for part in slices)
    half = limit // 2
    return (
        data[:half].decode(errors="ignore")
        + marker
        + data[-half:].decode(errors="ignore")
    )


def project_messages(
    messages: list[Data],
    history_bytes: int,
    recent_bytes: int | None = None,
    request: str = "",
) -> list[Data]:
    projected = []
    terms = (
        set(re.findall(rb"[a-z_]\w{3,}", request.lower().encode())[:32])
        if recent_bytes
        else set()
    )
    terms.difference_update(
        {b"file", b"files", b"please", b"with", b"this", b"that", b"from", b"then"}
    )
    # Preserve the last two exchanges. Mask older successes only on local runs.
    calls = [i for i, m in enumerate(messages) if m.get("tool_calls")]
    older = calls[-2] if recent_bytes and len(calls) > 2 else 0
    # Keep the latest complete assistant/tool exchange intact, including parallel IDs.
    recent = next(
        (
            i
            for i in range(len(messages) - 1, -1, -1)
            if messages[i]["role"] == "assistant" and messages[i].get("tool_calls")
        ),
        0,
    )
    for i, m in enumerate(messages):
        if m["role"] != "tool":
            projected.append(m)
            continue
        try:
            result = json.loads(m["content"])
        except (ValueError, TypeError):
            projected.append(m)
            continue
        if not isinstance(result, dict) or not isinstance(result.get("output"), str):
            projected.append(m)
            continue
        output = result["output"]
        flags: list[str] = []
        if not result.get("ok"):
            flags.append("error")
        if result.get("truncated"):
            flags.append("truncated")
        limit = history_bytes if i < recent and result.get("ok") else recent_bytes
        if i < older and result.get("ok"):
            limit = min(history_bytes, 512)
        if limit:
            data = output.encode()
            if len(data) > limit:
                output = excerpt(data, limit, terms)
        prefix = "[" + ", ".join(flags) + "] " if flags else ""
        projected.append(
            {**m, "content": prefix + output if output else prefix + "(empty)"}
        )
    return projected
