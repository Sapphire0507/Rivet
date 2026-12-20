import json
import os
import re
import sqlite3
import time
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING

from .context import project_messages
from .gateway import Data, Failure
from .privacy import clean_record, redact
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
    bytes_per_token: float = 3,
    *,
    drafting: bool = False,
    guidance: str = "",
) -> list[Data]:
    def count(value: object) -> int:
        return int((estimate(value) * 3) / bytes_per_token + 0.999)

    state.summary = ""
    base = [
        {"role": "system", "content": system},
        {
            "role": "user",
            "content": state.task
            + guidance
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
        if drafting and msg.get("tool_calls"):
            calls = []
            for call in msg["tool_calls"]:
                fn = call["function"]
                if fn["name"] in {"write_file", "batch_write"}:
                    try:
                        args = json.loads(fn["arguments"])
                        files = args.get("files", [args])
                        paths = [f["path"] for f in files]
                    except (
                        ValueError,
                        TypeError,
                        KeyError,
                        AttributeError,
                        RecursionError,
                    ):
                        paths = []
                    fn = dict(fn, arguments=json.dumps({"draft_paths": paths[:24]}))
                calls.append(dict(call, function=fn))
            msg = dict(msg, tool_calls=calls)
        groups[-1].append(msg)
    left = limit - count(base) - count(schemas) - 300
    keep: list[Data] = []
    for group in reversed(groups):
        cost = count(group)
        if cost > left:
            break
        left -= cost
        keep = group + keep
    if left < 0:
        raise Failure("context budget too small for task, plan and tools")
    omitted = state.messages[: len(state.messages) - len(keep)]
    if omitted:
        # Keep user requirements verbatim even if they fell outside the message window.
        requirements = [m["content"] for m in omitted if m["role"] == "user"]
        if requirements:
            base[-1]["content"] += "\nEarlier user requirements:\n" + "\n".join(
                requirements
            )
        summary = {
            "omitted": len(omitted),
            "pending": [
                t.get("path") for t in state.todos if t.get("status") != "done"
            ],
            "artifacts": state.changed[-10:],
            "failure": state.work.finding,
            "next": state.work.action,
            "revisit": "Read original sources before acting.",
        }
        state.summary = json.dumps(summary, ensure_ascii=False, separators=(",", ":"))
        if count(base + keep) + count(schemas) + count(state.summary) < limit:
            base[-1]["content"] += "\n" + state.summary
        if count(base + keep) + count(schemas) > limit:
            raise Failure("context budget too small to preserve user requirements")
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
        from .journal import migrate

        migrate(self.db, path)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,root TEXT,data TEXT,updated REAL);
  CREATE TABLE IF NOT EXISTS skill_settings(root TEXT,name TEXT,enabled INTEGER,body TEXT,PRIMARY KEY(root,name));
  CREATE TABLE IF NOT EXISTS trials(root TEXT NOT NULL, recorded INTEGER NOT NULL, payload TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,root TEXT NOT NULL,kind TEXT NOT NULL,body TEXT NOT NULL,source TEXT NOT NULL,updated REAL NOT NULL);
  CREATE TABLE IF NOT EXISTS note_state(note INTEGER PRIMARY KEY, revision INTEGER, confirmed INTEGER, valid INTEGER, confidence REAL, expires INTEGER);
  CREATE TABLE IF NOT EXISTS revisions(note INTEGER,revision INTEGER,body TEXT,source TEXT,updated INTEGER,PRIMARY KEY(note,revision));
  CREATE INDEX IF NOT EXISTS note_scope ON notes(root,kind);
  CREATE TABLE IF NOT EXISTS files(root TEXT,path TEXT,stamp TEXT,terms TEXT,PRIMARY KEY(root,path));""")

    def trial_history(self) -> list[Data]:
        return [
            dict(json.loads(row[0]), recorded=row[1])
            for row in self.db.execute(
                "SELECT payload,recorded FROM trials WHERE root=? ORDER BY rowid DESC LIMIT 50",
                (self.key,),
            )
        ]

    def experience(self, model: str) -> Data:
        # Count only completed tool outcomes, never the model's own evaluation.
        rows = self.db.execute(
            """SELECT json_extract(data,'$.events') FROM sessions WHERE root=? AND json_extract(data,'$.model')=? ORDER BY updated DESC LIMIT 12""",
            (self.key, model),
        )
        batches = [
            e["ok"]
            for (raw,) in rows
            for e in json.loads(raw or "[]")
            if e.get("tool") == "batch_write"
            and e.get("approval") != "denied"
            and "ok" in e
        ]
        return dict(
            batch_attempts=len(batches),
            batch_successes=sum(batches),
            prefer_single=len(batches) >= 4 and sum(batches) * 2 < len(batches),
        )

    def record_trial(self, trial: Data) -> None:
        with self.db:
            self.db.execute(
                "INSERT INTO trials VALUES(?,unixepoch(),?)",
                (self.key, json.dumps(trial)),
            )

    def remember(
        self, kind: str, body: str, source: str, confidence: float = 0.5, days: int = 0
    ) -> int:
        if not body.strip() or len(body) > 1200 or redact(body, self.root.cfg) != body:
            raise Denied("Invalid note or credentials detected")
        with self.db:
            cur = self.db.execute(
                "INSERT INTO notes(root,kind,body,source,updated) VALUES(?,?,?,?,unixepoch())",
                (self.key, kind, body, source),
            )
            note = int(cur.lastrowid or 0)
            self.db.execute(
                "INSERT INTO note_state VALUES(?,1,0,1,?,?)",
                (note, confidence, int(time.time()) + days * 86400 if days else None),
            )
            return note

    def revise(
        self,
        note: int,
        revision: int,
        body: str,
        source: str,
        valid: bool = True,
        confirmed: bool = False,
    ) -> str:
        if not body.strip() or len(body) > 1200 or redact(body, self.root.cfg) != body:
            raise Denied("Invalid note or credentials detected")
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO note_state SELECT id,1,0,1,0.5,NULL FROM notes WHERE root=? AND id=?",
                (self.key, note),
            )
            cur = self.db.execute(
                "UPDATE note_state SET revision=revision+1,valid=?,confirmed=?,confidence=? WHERE note=? AND revision=? AND note IN(SELECT id FROM notes WHERE root=?)",
                (valid, confirmed, 1 if confirmed else 0.5, note, revision, self.key),
            )
            if not cur.rowcount:
                raise Denied("Unknown note or stale revision")
            self.db.execute(
                "INSERT INTO revisions SELECT id,?,body,source,updated FROM notes WHERE id=?",
                (revision, note),
            )
            self.db.execute(
                "UPDATE notes SET body=?,source=?,updated=unixepoch() WHERE id=?",
                (body, source, note),
            )
        return "Memory revised"

    def notes(self, query: str = "", *, all_states: bool = False) -> list[Data]:
        terms = set(re.findall(r"[\\w.-]+", query.casefold()))
        now = time.time()
        found = []
        rows = self.db.execute(
            """SELECT id,kind,body,source,updated,coalesce(revision,1),confirmed,coalesce(valid,1),coalesce(confidence,0.5),expires FROM notes LEFT JOIN note_state ON note=id WHERE root=? ORDER BY id DESC""",
            (self.key,),
        )
        for i, k, b, s, t, v, c, active, confidence, expires in rows:
            valid = bool(active and (not expires or now < expires))
            if not all_states and not valid:
                continue
            text = f"{k} {b} {s}".casefold()
            matches = sum(term in text for term in terms)
            if terms and not matches:
                continue
            score = (
                matches * 4
                + bool(c) * 2
                + confidence
                + 1 / (1 + max(0, now - t) / 86400)
            )
            found.append(
                dict(
                    id=i,
                    kind=k,
                    body=b,
                    source=s,
                    updated=t,
                    revision=v,
                    confirmed=bool(c),
                    valid=valid,
                    confidence=confidence,
                    expires=expires,
                    score=round(score, 5),
                )
            )
        return sorted(found, key=lambda r: r["score"], reverse=True)[:30]

    def history(self, note: int) -> list[Data]:
        return [
            dict(revision=v, body=b, source=s, updated=t)
            for v, b, s, t in self.db.execute(
                "SELECT revision,r.body,r.source,r.updated FROM revisions r JOIN notes n ON n.id=r.note WHERE n.root=? AND n.id=? ORDER BY revision DESC LIMIT 20",
                (self.key, note),
            )
        ]

    def forget_note(self, note: int) -> bool:
        with self.db:
            if not self.db.execute(
                "DELETE FROM notes WHERE root=? AND id=?", (self.key, note)
            ).rowcount:
                return False
            self.db.execute("DELETE FROM note_state WHERE note=?", (note,))
            self.db.execute("DELETE FROM revisions WHERE note=?", (note,))
            return True

    def save(self, state: "State") -> None:
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO sessions VALUES(?,?,?,julianday('now'))",
                (
                    state.id,
                    self.key,
                    json.dumps(clean_record(asdict(state), self.root.cfg)),
                ),
            )

    def delete_session(self, session_id: str) -> None:
        with self.db:
            deleted = self.db.execute(
                "DELETE FROM sessions WHERE root=? AND id=?", (self.key, session_id)
            )
            if deleted.rowcount != 1:
                raise Failure("Unknown session for this workspace")

    def get(self, id: str) -> "State":
        from .agent import State

        row = self.db.execute(
            "SELECT data FROM sessions WHERE root=? AND id=?", (self.key, id)
        ).fetchone()
        if not row:
            raise Failure("unknown session for workspace")
        data = json.loads(row[0])
        from .control import Work

        if "work" in data:
            data["work"] = Work(**data["work"])
        state = State(**data)
        if state.work.outstanding:
            state.work.finding = "interrupted"
            state.work.action = (
                "Inspect current state before continuing. Previous approval expired."
            )
            state.work.outstanding = ""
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
                    terms = " ".join(
                        sorted(
                            set(re.findall(r"\w+", redact(text, self.root.cfg).lower()))
                        )
                    )
                    self.db.execute(
                        "INSERT OR REPLACE INTO files VALUES(?,?,?,?)",
                        (self.key, path, stamp, terms),
                    )
                else:
                    terms = row[0]
                score = len(words.intersection(terms.split())) + 2 * len(
                    words.intersection(re.findall(r"\w+", path.lower()))
                )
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
