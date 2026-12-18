"""Compile a short implementation strategy into observable file and test milestones."""

import json

from pydantic import Field

from .config import Strict
from .gateway import Data


class Deliverable(Strict):
    path: str = Field(max_length=200)
    action: str = Field(max_length=160)


class Blueprint(Strict):
    approach: str = Field(max_length=600)
    files: list[Deliverable] = Field(min_length=1, max_length=16)


def checklist(files: list[Data], verify: bool) -> list[Data]:
    items = [dict(path=f["path"], action=f["action"], status="pending") for f in files]
    if verify:
        items.append(
            dict(
                path="",
                action="Run tests and verify the latest changes",
                status="pending",
            )
        )
    items[0]["status"] = "active"
    return items


def observe(items: list[Data], tool: str, raw: str, result: Data) -> bool:
    if tool in {"batch_edit", "batch_write"} and result["ok"]:
        changed = False
        for edit in json.loads(raw)["files" if tool == "batch_write" else "edits"]:
            changed = (
                observe(items, "edit_file", json.dumps({"path": edit["path"]}), result)
                or changed
            )
        return changed
    if not items or tool not in {
        "write_file",
        "edit_file",
        "run_command",
        "delete_file",
        "move_file",
    }:
        return False
    try:
        args = json.loads(raw)
    except ValueError:
        return False
    if not isinstance(args, dict):
        return False
    before = [t["status"] for t in items]
    for item in items:
        if not item["path"]:
            if tool == "run_command" and args.get("verify") is True:
                item["status"] = "done" if result["ok"] else "blocked"
            elif result["ok"] or tool == "run_command":
                item["status"] = "pending"
        elif item["path"] == args.get("path") or (
            item["path"] == "*" and tool in {"edit_file", "write_file"}
        ):
            if item["path"] == "*" and result["ok"]:
                item["path"] = args["path"]
            if result["ok"]:
                item["status"] = (
                    "done" if tool in {"write_file", "edit_file"} else "pending"
                )
            elif item["status"] != "done":
                item["status"] = "blocked"
    for item in items:
        if item["status"] == "active":
            item["status"] = "pending"
    for item in items:
        if item["status"] == "pending":
            item["status"] = "active"
            break
    return before != [t["status"] for t in items]
