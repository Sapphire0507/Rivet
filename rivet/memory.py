import json
import os
import re
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING

from .context import project_messages
from .gateway import Data, Failure
from .workspace import Denied, Root

if TYPE_CHECKING:
    from .agent import State


def estimate(value: object) -> int:
    return (len(json.dumps(value, ensure_ascii=False).encode()) + 2) // 3


def budget(
    state: "State",
    system: str,
    schemas: list[Data],
    limit: int,
    history_bytes: int = 2048,
    recent_bytes: int | None = None,
) -> list[Data]:
    base = [
        {"role": "system", "content": system},
        {
            "role": "user",
            "content": state.task
            + (
                "\nDesign: "
                + state.approach
                + "\nChecklist: "
                + json.dumps(state.todos, ensure_ascii=False, separators=(",", ":"))
                if state.todos
                else ""
            )
            + ("\nCurrent plan: " + json.dumps(state.plan) if state.plan else ""),
        },
    ]
    groups: list[list[Data]] = []
    request = next(
        (m["content"] for m in reversed(state.messages) if m["role"] == "user"),
        state.task,
    )
    for msg in project_messages(state.messages, history_bytes, recent_bytes, request):
        if msg["role"] != "tool":
            groups.append([])
        groups[-1].append(msg)
    left = limit - estimate(base) - estimate(schemas) - 300
    keep: list[Data] = []
    for group in reversed(groups):
        cost = estimate(group)
        if cost > left:
            break
        left -= cost
        keep = group + keep
    if left < 0:
        raise Failure("context budget too small for task, plan and tools")
    omitted = state.messages[: len(state.messages) - len(keep)]
    if omitted:
        facts = [
            str(
                m.get("content")
                or [c["function"]["name"] for c in m.get("tool_calls", [])]
            )[:120]
            for m in omitted
            if m["role"] != "tool"
        ]
        state.summary = (
            f"{len(omitted)} messages omitted. Recent excerpts: "
            + " | ".join(facts)[-440:]
            + " Retrieve missing details before acting."
        )
        base[-1]["content"] += "\n" + state.summary
    return [*base, *keep]


class Store:
    def __init__(self, path: Path, root: Root):
        self.root = root
        self.key = str(root.path)
        path = path.expanduser()
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        os.close(fd)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,root TEXT,data TEXT,updated REAL);
  CREATE TABLE IF NOT EXISTS files(root TEXT,path TEXT,stamp TEXT,terms TEXT,PRIMARY KEY(root,path));""")

    def save(self, state: "State") -> None:
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO sessions VALUES(?,?,?,julianday('now'))",
                (state.id, self.key, json.dumps(asdict(state))),
            )

    def get(self, id: str) -> "State":
        from .agent import State

        row = self.db.execute(
            "SELECT data FROM sessions WHERE root=? AND id=?", (self.key, id)
        ).fetchone()
        if not row:
            raise Failure("unknown session for workspace")
        data = json.loads(row[0])
        state = State(**data)
        if "check_start" not in data and state.status == "failed":
            recover_legacy_check(state)
        for i in range(len(state.messages) - 1, -1, -1):
            msg = state.messages[i]
            if msg["role"] == "tool":
                continue
            if len(msg.get("tool_calls", [])) > len(state.messages) - i - 1:
                state.messages = state.messages[:i]
                state.messages.append(
                    {
                        "role": "user",
                        "content": "Interrupted during tools. Inspect current files before continuing.",
                    }
                )
            break
        return state

    def sessions(self) -> list[tuple[str, str, str]]:
        rows = self.db.execute(
            """SELECT id,json_extract(data,'$.model'),json_extract(data,'$.status'),
        json_type(data,'$.check_start') IS NULL AND json_extract(data,'$.events[#-1].error') LIKE 'rate limited%'
        FROM sessions WHERE root=? ORDER BY updated DESC""",
            (self.key,),
        ).fetchall()
        return [
            (
                sid,
                model,
                self.get(sid).status if legacy and status == "failed" else status,
            )
            for sid, model, status, legacy in rows
        ]

    async def retrieve(self, query: str) -> list[str]:
        import asyncio

        task = asyncio.create_task(asyncio.to_thread(self._index, query))
        try:
            return await asyncio.shield(task)
        except asyncio.CancelledError:
            await task
            raise

    def _index(self, query: str) -> list[str]:
        matches = []
        words = set(re.findall(r"\w+", query.lower()))
        with self.db:
            for path, info in self.root.walk(depth=12):
                if path.endswith("/") or info.st_size > 100000:
                    continue
                stamp = f"{info.st_ino}-{info.st_mtime_ns}-{info.st_size}"
                row = self.db.execute(
                    "SELECT terms FROM files WHERE root=? AND path=? AND stamp=?",
                    (self.key, path, stamp),
                ).fetchone()
                if not row:
                    try:
                        text = self.root.read(path)
                    except (Denied, UnicodeError):
                        continue
                    terms = " ".join(sorted(set(re.findall(r"\w+", text.lower()))))
                    self.db.execute(
                        "INSERT OR REPLACE INTO files VALUES(?,?,?,?)",
                        (self.key, path, stamp, terms),
                    )
                else:
                    terms = row[0]
                score = len(words.intersection(terms.split()))
                if score:
                    matches.append((score, path))
        return [p for _, p in sorted(matches, reverse=True)[:10]]


def recover_legacy_check(state: "State") -> None:
    """Interpret old 429-after-verification transcripts without rewriting the database."""
    error = state.events[-1].get("error", "") if state.events else ""
    if (
        not error.startswith("rate limited")
        or not state.latest_check()
        or len(state.messages) < 2
    ):
        return
    result = state.messages[-1]
    if result["role"] != "tool":
        return
    for message in reversed(state.messages[:-1]):
        if message["role"] == "tool":
            continue
        calls = message.get("tool_calls", [])
        if not calls or calls[-1]["id"] != result["tool_call_id"]:
            return
        function = calls[-1]["function"]
        if function["name"] != "run_command":
            return
        try:
            args = json.loads(function["arguments"])
            output = json.loads(result["content"])
            if args.get("verify") is True and output.get("ok") is True:
                state.verified_fallback(error)
        except (TypeError, ValueError, AttributeError):
            return
        return
