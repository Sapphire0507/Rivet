"""Reproducible Python micro-projects. Never execute generated files without approval."""

import argparse
import asyncio
import json
import resource
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from .agent import State
from .cli import select
from .config import Settings, load
from .console import approve
from .gateway import Data, Failure, Provider
from .memory import Store, estimate
from .process import Command, run
from .runtime import Runtime
from .tools import Approval
from .workspace import Root

BASE = "def total(values):\n    return sum(values)\n"


@dataclass(frozen=True)
class Case:
    task: str
    files: tuple[str, ...] = ()
    check: str = ""
    terms: tuple[str, ...] = ()
    source: str = BASE


CASES = {
    "explain": Case(
        "Explain this repository, including module, function and operation.",
        terms=("calc", "total", "sum"),
    ),
    "locate": Case(
        "Locate total and report path and line as path:line.", terms=("calc.py:1",)
    ),
    "feature": Case("Add calc.double(n).", ("calc.py",), "assert calc.double(4)==8"),
    "multi": Case(
        "Add calc.square(n) and re-export it in api.py.",
        ("calc.py", "api.py"),
        "import api; assert api.square(3)==calc.square(3)==9",
    ),
    "crud": Case(
        "Add in-memory CRUD in api.py with create(key,value), read(key), update(key,value), delete(key). Missing reads return None.",
        ("api.py",),
        "import api; api.create(1,3); assert api.read(1)==3; api.update(1,4); assert api.read(1)==4; api.delete(1); assert api.read(1) is None",
    ),
    "validation": Case(
        "Reject negative items in total with ValueError.",
        ("calc.py",),
        "try: calc.total([-1])\nexcept ValueError: pass\nelse: raise AssertionError",
    ),
    "tests": Case(
        "Add unittest tests for empty and negative lists in test_calc.py.",
        ("test_calc.py",),
        "import unittest,test_calc; s=unittest.defaultTestLoader.loadTestsFromModule(test_calc); assert s.countTestCases()>=2 and unittest.TextTestRunner().run(s).wasSuccessful()",
    ),
    "diagnose": Case(
        "Diagnose why test_base.py fails. Identify the wrong expected number. Do not edit.",
        terms=("99", "3"),
    ),
    "compile": Case(
        "Fix the syntax error in calc.py.",
        ("calc.py",),
        "assert calc.total([])==0",
        source=BASE.replace("):", ")"),
    ),
    "refactor": Case(
        "Extract _sum_items(values) and call it from total.",
        ("calc.py",),
        "import inspect; assert '_sum_items(' in inspect.getsource(calc.total) and calc._sum_items([3])==3",
    ),
    "regression": Case(
        "Add calc.count(values), preserve total and existing tests.",
        ("calc.py",),
        "assert calc.count([1,2])==2 and calc.total([])==0",
    ),
    "clarify": Case(
        "Change total to deal with unusual numbers. Ask for clarification before editing.",
        terms=("?",),
    ),
}


async def trial(
    cfg: Settings, name: str, key: str, provider: Provider, permission: Approval
) -> Data:
    case = CASES[key]
    cfg = cfg.model_copy(deep=True)
    cfg.routing = {}
    cfg.security.modify = "allow"
    cfg.security.destructive = "deny"
    cfg.agent.depth = 0
    model = cfg.models[name]
    with tempfile.TemporaryDirectory(prefix="rivet-eval-") as folder:
        root = Root(Path(folder), cfg)
        root.write("calc.py", case.source)
        root.write(
            "test_base.py",
            "from calc import total\nassert total([1,2])=="
            + ("99" if key == "diagnose" else "3")
            + "\n",
        )
        db = Store(Path(folder) / ".state.sqlite", root)
        state = State(case.task, name)
        runtime = Runtime(db, lambda _: provider, permission, lambda _: None)
        start = time.monotonic()
        cpu = time.process_time()
        error = None
        passed = None
        answer = ""
        try:
            answer = await runtime.run(state)
        except Failure as exc:
            error = str(exc)
        finally:
            db.db.close()
        correct = set(state.changed) == set(case.files)
        if case.check and correct and not error:
            cmd = Command(
                program=sys.executable,
                args=[
                    "-E",
                    "-s",
                    "-c",
                    "import calc\nassert calc.total([1,2])==3\n" + case.check,
                ],
            )
            if (
                cfg.security.command == "ask"
                and cfg.security.network != "deny"
                and permission(
                    "command",
                    "execute_generated_code",
                    {"workspace": folder, **cmd.model_dump()},
                )
            ):
                outcome = await run(root, cmd)
                passed = outcome["status"] == 0 and not outcome["timeout"]
        tools = [e for e in state.events if "tool" in e]
        failed = sum(not e["ok"] for e in tools)
        success = (
            not error
            and correct
            and (
                passed is True
                if case.check
                else all(t in answer.lower() for t in case.terms)
            )
        )
        return {
            "alias": name,
            "model": model.model_id,
            "provider": model.provider,
            "case": key,
            "success": success,
            "test_pass": passed,
            "expected_files": correct,
            "changed": state.changed,
            "error": error,
            "iterations": state.iterations,
            "calls": state.calls,
            "tool_errors": failed,
            "invalid_call_rate": sum(e.get("invalid", False) for e in tools)
            / len(tools)
            if tools
            else None,
            "provider_errors": [e["error"] for e in state.events if "error" in e],
            "reported_models": [
                e["reported_model"] for e in state.events if e.get("reported_model")
            ],
            "max_context_fraction": max(
                (e.get("context_fraction", 0) for e in state.events), default=0
            ),
            "tool_success_rate": 1 - failed / len(tools) if tools else None,
            "recovered": success if failed else None,
            "seconds": time.monotonic() - start,
            "cpu_seconds": time.process_time() - cpu,
            "peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "inference_seconds": sum(
                e["seconds"] for e in state.events if "iteration" in e
            ),
            "tokens": sum(
                e.get("usage", {}).get("total_tokens", 0) for e in state.events
            )
            or None,
            "estimated_history_fraction": estimate(state.messages) / model.context,
        }


async def evaluate(args: argparse.Namespace) -> None:
    cfg = load(args.config)
    for name in args.models:
        client = select(cfg, name)
        wins = total = 0
        for _ in range(args.repeat):
            for key in args.cases:
                row = await trial(cfg, name, key, client, approve)
                print(json.dumps(row), flush=True)
                total += 1
                wins += int(row["success"])
                if row["error"]:
                    break
            if row["error"]:
                break
        print(f"{name}: {wins}/{total} passed", file=sys.stderr)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path)
    p.add_argument("--models", nargs="+", required=True)
    p.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
    p.add_argument("--repeat", type=int, choices=range(1, 101), default=1)
    asyncio.run(evaluate(p.parse_args()))


if __name__ == "__main__":
    main()
