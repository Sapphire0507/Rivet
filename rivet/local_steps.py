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
        # Restrict conjunction parsing to an explicit leading filename list.
        listing = re.match(
            r"(?i)^create (?:the )?(?:files? )?((?:[\w/-]+\.\w+)(?:(?:,\s*(?:and )?| and )[\w/-]+\.\w+)+)",
            request,
        )
        if listing:
            paths = list(dict.fromkeys(re.findall(r"[\w/-]+\.\w+", listing[1]) + paths))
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
            if data["content"].lstrip().startswith("```"):
                return (
                    "Expected a single complete Python module for "
                    + path
                    + ". Received incomplete or ambiguous Markdown. Return only the requested source."
                )
            header = re.fullmatch(
                r"#\s*(?:file:\s*)?([\w./-]+\.py)",
                data["content"].lstrip().splitlines()[0].strip(),
                re.I,
            )
            if header and header[1] not in (path, PurePosixPath(path).name):
                return f"Wrong module {header[1]}. Generate only {path}."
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
                return f"Python syntax error in {path} at line {e.lineno}, column {e.offset}: {e.msg}. Regenerate valid Python."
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

    def observe(self, result: Data, repairs: int = 4) -> None:
        if result["ok"]:
            self.completed.append(self.paths.pop(0))
            self.attempts = 0
        else:
            self.attempts += 1
            if result["output"] == "rejected" or self.attempts > repairs:
                raise Failure("File creation stopped: " + result["output"][:100])


def repair_python_draft(source: str) -> str:
    """Fix only compiler-located JSON escaping artifacts. All edits succeed together."""
    if len(source) > 100_000:
        return source
    candidate = source
    # Only unwrap a single complete Python block, never prose or unfinished output.
    lines = source.strip().splitlines(keepends=True)
    if (
        len(lines) >= 3
        and lines[0].strip().lower() in {"```python", "```py", "```"}
        and lines[-1].strip() == "```"
        and not any(line.strip().startswith("```") for line in lines[1:-1])
    ):
        candidate = "".join(lines[1:-1])
        if not candidate.strip():
            return source
    for _ in range(4):
        try:
            compile(candidate, "<draft>", "exec", dont_inherit=True)
            return candidate
        except SyntaxError as exc:
            line = exc.lineno
            if not line or line < 1:
                return source
            lines = candidate.splitlines(keepends=True)
            if exc.msg == "unmatched '}'" and exc.offset and line <= len(lines):
                index = sum(map(len, lines[: line - 1])) + exc.offset - 1
                if candidate[index:].rstrip() != "}":
                    return source
                candidate = candidate[:index] + candidate[index + 1 :]
            elif (
                "unterminated" in exc.msg
                and "string literal" in exc.msg
                and line < len(lines)
                and re.fullmatch(r"""['"]\s*[\])},]*\s*""", lines[line])
            ):
                before = lines[line - 1].rstrip("\r\n")
                if before.endswith("\\"):
                    return source
                lines[line - 1] = before + "\\n"
                candidate = "".join(lines)
            else:
                return source
        except (ValueError, RecursionError, OverflowError):
            return source
    return source


def labeled_module(source: str, path: str) -> str:
    """Extract a unique, explicitly named block without accepting sibling paths."""
    if not source.lstrip().startswith("```") or len(source) > 100_000:
        return source
    lines = source.strip().splitlines(keepends=True)
    fences = [i for i, line in enumerate(lines) if line.strip().startswith("```")]
    if (
        len(fences) == 2
        and fences[0] == 0
        and lines[0].strip().lower() in {"```", "```py", "```python"}
        and lines[fences[1]].strip() == "```"
    ):
        inner = "".join(lines[1 : fences[1]])
        if inner.strip() and not re.fullmatch(
            r"#\s*(?:file:\s*)?[\w./-]+\.py", lines[1].strip(), re.I
        ):
            return inner
    blocks = []
    current = None
    label = re.compile(r"^#\s*(?:file:\s*)?([\w./-]+\.py)\s*$", re.I)
    for line in source.splitlines(keepends=True):
        if current is None:
            if line.strip().startswith("```"):
                current = [line]
        elif line.strip() == "```":
            if len(current) > 1 and current[0].strip().lower() in (
                "```python",
                "```py",
                "```",
            ):
                found = label.fullmatch(current[1].strip())
                if found and found[1] in (path, PurePosixPath(path).name):
                    blocks.append("".join(current[1:]))
            current = None
        else:
            current.append(line)
    if current is None and len(blocks) == 1:
        return blocks[0]
    return source


def bind_test_imports(source: str, path: str, completed: list[str]) -> str:
    """Only bind missing module references to siblings created by this plan."""
    target = PurePosixPath(path)
    if not target.name.startswith("test_") or not completed:
        return source
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError):
        return source
    siblings = {
        p.stem
        for p in map(PurePosixPath, completed)
        if p.parent == target.parent and p.suffix == ".py" and p.stem.isidentifier()
    }
    used = set()
    bound = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            used.add(node.value.id)
        elif isinstance(node, ast.alias):
            bound.add(node.asname or node.name.split(".")[0])
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
    missing = sorted((used & siblings) - bound)
    if not missing:
        return source
    # Retain the header, docstring and __future__ imports in their original positions.
    index = tree.body[0].lineno - 1
    for i, stmt in enumerate(tree.body):
        if (isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__") or (
            not i
            and isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and isinstance(stmt.value.value, str)
        ):
            index = stmt.end_lineno or stmt.lineno
        else:
            break
    lines = source.splitlines(keepends=True)
    lines[index:index] = ["import " + name + "\n" for name in missing]
    return "".join(lines)


def prepare_draft(
    function: Data,
    expected: list[str],
    allow_prefix: bool,
    completed: list[str] | None = None,
) -> tuple[int, list[str]]:
    """Accept only an ordered prefix of implicit file groups. Keep all normal validation and consent."""
    count = len(expected)
    try:
        args = json.loads(function["arguments"])
    except (ValueError, RecursionError):
        return count, []
    if not isinstance(args, dict):
        return count, []
    files = args.get("files") if function["name"] == "batch_write" else [args]
    if (
        not isinstance(files, list)
        or not 1 <= len(files) <= count
        or (len(files) != count and not allow_prefix)
    ):
        return count, []
    if not all(
        isinstance(f, dict)
        and f.get("path") == path
        and isinstance(f.get("content"), str)
        for f, path in zip(files, expected, strict=False)
    ):
        return count, []
    repaired = []
    for item in files:
        path = item["path"]
        if path.endswith(".py"):
            fixed = repair_python_draft(labeled_module(item["content"], path))
            fixed = bind_test_imports(fixed, path, completed or [])
            if fixed != item["content"]:
                repaired.append(path)
                item["content"] = fixed
    if repaired:
        function["arguments"] = json.dumps(args, ensure_ascii=False)
    return len(files), repaired


def recover_fenced_test(
    messages: list[Data], events: list[Data], objective: str, path: str
) -> str | None:
    """Find the first test draft rejected for its wrapper in this objective only."""
    if not PurePosixPath(path).name.startswith("test_") or not path.endswith(".py"):
        return None
    operations = {
        e["operation"]
        for e in events
        if e.get("objective_id") == objective
        and e.get("tool") == "write_file"
        and e.get("invalid")
        and "operation" in e
    }
    for prior, msg in zip(messages, messages[1:], strict=False):
        if msg.get("role") != "tool" or len(prior.get("tool_calls", [])) != 1:
            continue
        call = prior["tool_calls"][0]
        if (
            call.get("id") != msg.get("tool_call_id")
            or call["function"]["name"] != "write_file"
        ):
            continue
        try:
            result = json.loads(msg["content"])
            args = json.loads(call["function"]["arguments"])
            if result.get("operation") not in operations or not result[
                "output"
            ].startswith("Expected a single complete Python module for "):
                continue
            if (
                args.get("path") == path
                and isinstance(args.get("content"), str)
                and "[redacted]" not in args["content"]
            ):
                if labeled_module(args["content"], path) != args["content"]:
                    return args["content"]
        except (ValueError, KeyError, AttributeError, TypeError, RecursionError):
            continue
    return None


def write_group(
    paths: list[str],
    todos: list[Data],
    output: int,
    limit: int,
    *,
    explicit: bool = False,
    recovery: bool = False,
) -> tuple[int, str]:
    """Pack an ordered prefix. Estimates include JSON overhead and leave headroom."""
    if not paths:
        return 0, ""
    if recovery:
        return 1, "Repair one file before retrying batches"
    if len(paths) == 1:
        return 1, "Last pending file"
    if explicit:
        return min(24, len(paths)), "Requested batch"
    if limit <= 1:
        return 1, "Automatic batching disabled"
    if output < 2048:
        return min(limit, len(paths), 2), "Compact model pair"
    actions = {t.get("path"): str(t.get("action", "")) for t in todos}
    remaining = output * 9 // 10
    count = 0
    for path in paths[:limit]:
        file = PurePosixPath(path)
        action = actions.get(path, "")
        if file.name == "__init__.py":
            cost = 120
        elif file.name.startswith("test_") or file.stem.endswith("_test"):
            if any(
                PurePosixPath(p).stem
                == file.stem.removeprefix("test_").removesuffix("_test")
                for p in paths[:count]
            ):
                return count, "Write the implementation before its tests"
            cost = 1550
        elif file.stem in {
            "cli",
            "database",
            "business_logic",
            "service",
            "server",
        } or re.search(
            r"(?i)\b(?:argparse|migration|CRUD|persistence|authentication)\b", action
        ):
            cost = 2150
        elif file.suffix in {".md", ".rst"}:
            cost = 650
        elif file.suffix in {".txt", ".ini", ".toml", ".json", ".cfg", ".yaml", ".yml"}:
            cost = 220
        else:
            cost = 1050 if output >= 3000 else 800
        cost += max(0, len(action) - 60) * 3 + len(path)
        if cost > remaining:
            break
        count += 1
        remaining -= cost
    return (
        (count, "Fits output budget")
        if count >= 2
        else (1, "Next pair may exceed output budget")
    )
