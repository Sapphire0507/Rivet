"""Objective-scoped state. The transcript and tool outputs remain in State."""

import hashlib
import json
import re
import time
import uuid
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from pydantic import Field

from .config import Strict
from .gateway import Data

if TYPE_CHECKING:
    from .agent import State


class Question(Strict):
    question: str = Field(max_length=450)


@dataclass
class Work:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    examples: list[str] = field(default_factory=list)
    scope: str = ""
    objective: str = ""
    requirements: list[str] = field(default_factory=list)
    question: str = ""
    strategy: str = "direct"
    requires_write: bool = False
    requires_check: bool = False
    wrote: bool = False
    finding: str = ""
    action: str = ""
    fingerprint: str = ""
    repeats: int = 0
    repairs: int = 0
    result: str = "pending"
    pending_syntax: str = ""
    outstanding: str = ""
    decision: str = ""
    clarification: str = ""
    observations: int = 0
    blocked: bool = False
    hypotheses: list[Data] = field(default_factory=list)
    decisions: list[Data] = field(default_factory=list)

    def ask(self, question: str) -> str:
        self.question = question
        return "Waiting for user input. No permissions granted."

    def begin(self, request: str) -> None:
        self.objective = request
        self.requirements = [
            line.strip() for line in request.splitlines() if line.strip()
        ]

    def unmet(self, state: "State", planning: bool) -> str:
        if self.requires_write and not self.wrote:
            return "No successful file write or edit was recorded for this request."
        if self.blocked:
            return "A requested operation was denied. No completion is claimed."
        if self.pending_syntax:
            return "Syntax error remains unresolved. Correct the rejected file."
        if self.requires_check and not state.latest_check():
            return (
                "No current verification command was recorded for the requested tests."
            )
        current = state.latest_check()
        if (
            self.scope
            and self.requires_check
            and current
            and current["status"] == 0
            and any(t["path"].endswith(".py") for t in state.todos)
        ):
            args = current.get("args", [])
            runner = str(current.get("program", "")).split("/")[-1]
            if not (
                runner in {"pytest", "py.test"}
                or (
                    runner.startswith("python")
                    and (
                        args[:2] in (["-m", "unittest"], ["-m", "pytest"])
                        or (args and args[0].split("/")[-1].startswith("test_"))
                    )
                )
            ):
                return "Run the requested Python suite with verification enabled."
        example = re.search(
            r"(?i)\b(?:execute|run) (?:at least )?(three|two|one|\d+) (?:example )?CLI (?:operations|examples|commands)",
            self.objective,
        )
        check = state.latest_check()
        if example and (not check or check["status"] == 0):
            number = {"one": 1, "two": 2, "three": 3}.get(example[1].lower())
            required = number or int(example[1])
            if len(self.examples) < required:
                return f"Run {required - len(self.examples)} more distinct CLI examples with visible output, then rerun the tests."
        if planning:
            return "A valid implementation plan is required."
        if any(
            t["status"] != "done" and (t["path"] or not state.latest_check())
            for t in state.todos
        ):
            return "Checklist incomplete. Finish remaining files and verification."
        return ""

    def observe(self, name: str, raw: str, result: Data) -> Data:
        self.observations += 1
        category, action = classify(name, result)
        output = result["output"]
        if result["ok"] and name == "run_command":
            action_args = json.loads(raw)
            commands = action_args.get("args", [])
            if commands and any(
                arg.endswith(".py") and not arg.split("/")[-1].startswith("test_")
                for arg in commands[:1]
            ):
                try:
                    evidence = json.loads(output)
                    fingerprint = hashlib.sha256(
                        json.dumps(commands).encode()
                    ).hexdigest()
                    if (
                        evidence.get("stdout", "").strip()
                        and fingerprint not in self.examples
                    ):
                        self.examples.append(fingerprint)
                except (ValueError, AttributeError):
                    pass
        if category == "permission":
            optional_command = (
                name == "run_command"
                and self.wrote
                and not (
                    self.requires_check
                    or re.search(
                        r"(?i)\b(run|execute|verify|check|test|build)\b", self.objective
                    )
                )
            )
            unsolicited_delete = (
                name == "delete_file"
                and re.match(r"(?i)^\s*explain\b", self.objective)
                and not re.search(r"(?i)\b(delete|remove)\b", self.objective)
            )
            if not (optional_command or unsolicited_delete):
                self.blocked = True
        if category == "syntax" and name != "run_command":
            self.pending_syntax = output[:280]
        if result["ok"] and name in {
            "write_file",
            "batch_write",
            "edit_file",
            "batch_edit",
        }:
            self.examples.clear()
            self.wrote = True
            args = json.loads(raw)
            for entry in args.get("files", args.get("edits", [args])):
                if self.pending_syntax.startswith(
                    "Python syntax error in " + entry["path"] + " at "
                ):
                    self.pending_syntax = ""
        if name == "run_command" and not result["ok"]:
            try:
                payload = json.loads(output)
                if isinstance(payload, dict):
                    payload.pop("pid", None)
                    output = json.dumps(payload, sort_keys=True)
            except ValueError:
                pass
        if not result["ok"] and name in {"write_file", "batch_write"}:
            try:
                raw = json.dumps(json.loads(raw), sort_keys=True, ensure_ascii=False)
            except (ValueError, RecursionError):
                pass
        signature = hashlib.sha256(
            json.dumps([name, raw, category, output], ensure_ascii=False).encode()
        ).hexdigest()
        self.repeats = self.repeats + 1 if signature == self.fingerprint else 1
        self.fingerprint = signature
        self.finding, self.action = category, action
        return {"failure": category, "next_action": action} if category else {}

    def assess(self, state: "State") -> str:
        if state.status == "waiting":
            return "awaiting input"
        if state.status in {"failed", "cancelled", "checks_failed"}:
            return state.status
        if self.unmet(state, False):
            return "partial" if self.wrote else "incomplete"
        if state.status == "checks_passed":
            return "verified"
        if state.status == "unverified":
            return "completed without verification" if self.wrote else "unverified"
        return state.status


def classify(name: str, result: Data) -> tuple[str, str]:
    if result["ok"]:
        return "", ""
    text = result["output"].lower()
    if text == "rejected":
        return "permission", "Respect the denial. Do not retry this operation."
    if "syntax error" in text or "syntaxerror" in text or "indentationerror" in text:
        return (
            "syntax",
            "Correct the indicated source line and rerun the failing check.",
        )
    if "tool unavailable" in text or "load_tools" in text:
        return "unsupported", "Discover the specific tool before retrying."
    if result.get("invalid"):
        return "arguments", "Review the schema and correct the arguments."
    if "read current" in text or "concurrent" in text:
        return "conflict", "Read the current file and preserve intervening changes."
    if "executable missing" in text or "filenotfounderror" in text:
        return "environment", "Inspect runtimes. Do not repeat a missing executable."
    if name == "run_command":
        try:
            if json.loads(text).get("timeout"):
                return "timeout", "Narrow the command before retrying."
        except (ValueError, AttributeError):
            pass
        return "command", "Inspect the exit status and diagnostics before retrying."
    return "environment", "Check the target and prerequisites before changing approach."


def envelope(session: str, work: Work, role: str) -> Data:
    return dict(
        version=1,
        event_id=uuid.uuid4().hex,
        at=time.time(),
        agent_id=session,
        objective_id=work.id,
        role=role,
    )


class Finding(Strict):
    explanation: str = Field(max_length=350)
    evidence: list[int] = Field(default_factory=list, max_length=8)
    counterexamples: list[int] = Field(default_factory=list, max_length=8)
    next_check: str = Field(max_length=180)
    confidence: float = Field(ge=0, le=1)


def record_hypothesis(state: "State", **kwargs: object) -> str:
    from .workspace import Denied

    finding = Finding.model_validate(kwargs)
    ids = {
        e["operation"]
        for e in state.events
        if "operation" in e and e.get("objective_id") == state.work.id
    }
    if (set(finding.evidence) | set(finding.counterexamples)) - ids:
        raise Denied("Reference observed operation numbers for this objective")
    if set(finding.evidence) & set(finding.counterexamples):
        raise Denied("Evidence cannot also be a counterexample")
    state.work.hypotheses = (state.work.hypotheses + [finding.model_dump()])[-4:]
    state.work.strategy = "diagnose"
    return "Unverified hypothesis recorded. Perform the proposed check and revise against observations."


class Decision(Strict):
    choice: str = Field(max_length=300)
    evidence: list[int] = Field(default_factory=list, max_length=8)


def record_decision(state: "State", choice: str, evidence: list[int]) -> str:
    from .workspace import Denied

    ids = {
        e["operation"]
        for e in state.events
        if e.get("ok")
        and "operation" in e
        and e.get("objective_id") == state.work.id
        and e.get("tool") not in ("record_decision", "record_hypothesis")
    }
    if set(evidence) - ids:
        raise Denied("Only successful observed operations can be cited")
    kind = "proposal with references" if evidence else "assumption"
    state.work.decisions = (
        state.work.decisions + [dict(choice=choice, evidence=evidence, kind=kind)]
    )[-8:]
    return kind
