"""Workspace-scoped write recovery. Only explicit human actions may undo a write."""

import fcntl
import hashlib
import json
import os
import sqlite3
import tempfile
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

from .gateway import Data, Failure
from .privacy import redact

if TYPE_CHECKING:
    from .memory import Store


def migrate(db: sqlite3.Connection, path: Path) -> None:
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version > 1:
        raise Failure("Database is newer than this runtime")
    if version:
        return
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone():
        fd, name = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".pre-v1-")
        os.close(fd)
        copy = sqlite3.connect(name)
        try:
            db.backup(copy)
        finally:
            copy.close()
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            """CREATE TABLE IF NOT EXISTS mutations(id TEXT PRIMARY KEY,root TEXT,session TEXT,status TEXT,items TEXT,created REAL)"""
        )
        db.execute("PRAGMA user_version=1")


def digest(text: str | None) -> str | None:
    return None if text is None else hashlib.sha256(text.encode()).hexdigest()


class Journal:
    def __init__(self, store: "Store", session: str):
        self.store = store
        self.session = session

    def begin(self, before: dict[str, str], after: dict[str, str]) -> str:
        key = uuid.uuid4().hex
        rows = []
        for path, new in after.items():
            old = before.get(path)
            if old == new:
                continue
            if old is not None and old != redact(old, self.store.root.cfg):
                raise Failure("Cannot journal a masked file")
            rows.append(
                dict(path=path, before=digest(old), after=digest(new), original=old)
            )
        with self.store.db:
            self.store.db.execute(
                "INSERT INTO mutations VALUES(?,?,?,'pending',?,julianday('now'))",
                (key, self.store.key, self.session, json.dumps(rows)),
            )
        return key

    def finish(self, key: str, status: str) -> None:
        with self.store.db:
            self.store.db.execute(
                "UPDATE mutations SET status=?,items='[]' WHERE root=? AND id=?",
                (status, self.store.key, key),
            )

    def pending(self) -> list[Data]:
        return [
            dict(id=k, session=s, paths=[r["path"] for r in json.loads(items)])
            for k, s, items in self.store.db.execute(
                "SELECT id,session,items FROM mutations WHERE root=? AND status='pending'",
                (self.store.key,),
            )
        ]

    def resolve(self, key: str, undo: bool) -> None:
        root = self.store.root
        with root.directory() as fd:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Failure("Wait for the active run to finish") from None
            row = self.store.db.execute(
                "SELECT items FROM mutations WHERE root=? AND id=? AND status='pending'",
                (self.store.key, key),
            ).fetchone()
            if not row:
                raise Failure("No pending write in this workspace")
            if not undo:
                self.finish(key, "kept")
                return
            pending = []
            for item in json.loads(row[0]):
                path = item["path"]
                try:
                    current = root.read(path)
                except FileNotFoundError:
                    current = None
                if digest(current) == item["before"]:
                    continue
                if (
                    current is None
                    or digest(current) != item["after"]
                    or digest(item["original"]) != item["before"]
                ):
                    raise Failure("File changed since interruption. Inspect " + path)
                permission = "destructive" if item["original"] is None else "modify"
                if getattr(root.cfg.security, permission) == "deny":
                    raise Failure("Recovery blocked by policy")
                pending.append((path, current, item["original"]))
            for path, current, original in reversed(pending):
                if original is None:
                    root.rollback_creation(path, current)
                else:
                    root.write(path, original, current)
            self.finish(key, "reverted")
