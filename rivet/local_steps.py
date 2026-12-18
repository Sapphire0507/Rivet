"""Small-model hints for unambiguous new-file requests."""

import ast
import json
import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from .gateway import Data, Failure


@dataclass
class Creation:
    paths: list[str] = field(default_factory=list)
    completed: list[str] = field(default_factory=list)
    attempts: int = 0
    receipt_only: bool = False
    needs_check: bool = False
    command: list[str] = field(default_factory=list)
    unittest: bool = False

    @classmethod
    def parse(cls, request: str) -> "Creation":
        request = re.sub(r"^please +", "", request.strip(), flags=re.I)
        if not re.match(r"^(?:please )?create\s", request.strip(), re.I):
            return cls()
        # Only target explicit filenames. Do not derive paths from imports or shell examples.
        if re.search(
            r"\b(?:unless|instead|before|if|without|overwrite|replace|delete|move|edit|existing|not|never|inspect|first|ask)\b",
            request.splitlines()[0],
            re.I,
        ):
            return cls()
        pattern = r"(?:^create\s+(?:(?:a |new |file |called |named )*)|\bthen\s+(?:create\s+)?|^\s*(?:[-*]|\d+[.)])\s+)[`'\"]?([\w-]+(?:/[\w-]+)*(?:\.[a-z0-9_-]+)+)(?=[\s`\x27\x22,;:]|\.$|$)"
        paths = re.findall(pattern, request, re.I | re.M)
        parent = re.match(
            r"create (?:a )?(?:folder|directory) (?:called |named )?[`'\"]?([\w-]+)\b",
            request,
            re.I,
        )
        if parent:
            paths = [parent[1] + "/" + p if "/" not in p else p for p in paths]
        simple = (
            bool(paths)
            and len(request.splitlines()) == 1
            and not re.search(
                r"\b(?:test|tests|run|execute|verify|explain|check|install|report|review|build|print|show|also|after|and then)\b",
                request,
                re.I,
            )
        )
        if len(re.findall(r"\b[\w-]+\.\w+", request)) != len(paths):
            simple = False
        verify = bool(
            paths
            and re.search(
                r"(?im)^(?:please )?run (?:the )?(?:tests|pytest|python3? -m (?:pytest|unittest))\b",
                request,
            )
        )
        explicit = re.search(
            r"(?im)^run (?:the tests using )?(python3? -m (?:pytest|unittest)(?: +[a-z0-9_./-]+)*)[.]? *$",
            request,
        )
        return cls(
            list(dict.fromkeys(paths)),
            receipt_only=simple,
            needs_check=verify,
            command=explicit[1].rstrip(".").split() if explicit else [],
            unittest=bool(re.search(r"\bunittest\b", request, re.I)),
        )

    def test_module(self) -> str:
        path = PurePosixPath(self.paths[0])
        if path.name.startswith("test_") and path.suffix == ".py":
            module = path.stem[5:]
            if (
                module.isidentifier()
                and str(path.with_name(module + ".py")) in self.completed
            ):
                return module
        return ""

    def validate_batch(self, raw: str, count: int) -> str:
        trial = Creation(
            paths=self.paths.copy(),
            completed=self.completed.copy(),
            unittest=self.unittest,
        )
        try:
            obj = json.loads(raw)
        except (ValueError, RecursionError):
            return "Invalid batch arguments"
        files = obj.get("files") if isinstance(obj, dict) else None
        if not isinstance(files, list) or len(files) != count:
            return f"Expected {count} files in order"
        for item in files:
            if problem := trial.validate(json.dumps(item)):
                return problem
            trial.completed.append(trial.paths.pop(0))
        return ""

    def validate(self, raw: str) -> str:
        path = self.paths[0]
        try:
            data = json.loads(raw)
        except (ValueError, RecursionError):
            return "Invalid write arguments"
        if (
            not isinstance(data, dict)
            or data.get("path") != path
            or not isinstance(data.get("content"), str)
            or not data["content"].strip()
        ):
            return "Expected nonempty content for " + path
        if path.endswith(".py"):
            try:
                tree = ast.parse(data["content"], filename=path)
                if module := self.test_module():
                    imports = {
                        alias.name.split(".")[-1]
                        for node in ast.walk(tree)
                        if isinstance(node, ast.Import)
                        for alias in node.names
                    }
                    imports.update(
                        node.module.split(".")[-1]
                        for node in ast.walk(tree)
                        if isinstance(node, ast.ImportFrom) and node.module
                    )
                    if module not in imports:
                        return f"Import {module} and test its functions directly."
                    direct = {
                        a.asname or a.name
                        for node in tree.body
                        if isinstance(node, ast.Import)
                        for a in node.names
                    }
                    if module in direct and any(
                        isinstance(n, ast.Call)
                        and isinstance(n.func, ast.Name)
                        and n.func.id == module
                        for n in ast.walk(tree)
                    ):
                        return f"Use {module}.function_name(...) instead of calling the module."
                    if (
                        self.unittest
                        and "unittest" not in direct
                        and any(
                            isinstance(n, ast.Name) and n.id == "unittest"
                            for n in ast.walk(tree)
                        )
                    ):
                        return (
                            "Add import unittest before referencing unittest.TestCase."
                        )
                    if self.unittest and not any(
                        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and node.name.startswith("test")
                        for node in ast.walk(tree)
                    ):
                        return (
                            "Define test methods on unittest.TestCase, with assertions."
                        )
            except SyntaxError as e:
                return f"Python syntax error at line {e.lineno}: {e.msg}. Regenerate valid Python."
            except (RecursionError, ValueError):
                return "Invalid Python source."
        return ""

    def check_schema(self, schemas: list[Data]) -> list[Data]:
        fn = next(
            t["function"] for t in schemas if t["function"]["name"] == "run_command"
        )
        p = fn["parameters"]
        props = {key: p["properties"][key] for key in ("program", "args")}
        if any(path.endswith(".py") for path in self.completed):
            props["program"] = {
                "type": "string",
                "enum": ["python", "python3", "pytest"],
            }
        if self.command:
            props["program"] = {"type": "string", "enum": [self.command[0]]}
            props["args"] = {
                "type": "array",
                "items": {"type": "string"},
                "enum": [self.command[1:]],
            }
        props["verify"] = {"type": "boolean", "enum": [True]}
        return [
            {
                "type": "function",
                "function": {
                    **fn,
                    "parameters": {**p, "properties": props, "required": list(props)},
                },
            }
        ]

    def focus(self, schemas: list[Data]) -> list[Data]:
        fn = next(
            t["function"] for t in schemas if t["function"]["name"] == "write_file"
        )
        params = fn["parameters"]
        properties = {
            "path": {"type": "string", "enum": [self.paths[0]]},
            "content": {"type": "string", "minLength": 1},
        }
        return [
            {
                "type": "function",
                "function": {**fn, "parameters": {**params, "properties": properties}},
            }
        ]

    def observe(self, result: Data) -> None:
        if result["ok"]:
            self.completed.append(self.paths.pop(0))
            self.attempts = 0
        else:
            self.attempts += 1
            if result["output"] == "rejected" or self.attempts >= 2:
                raise Failure("File creation stopped: " + result["output"][:100])
