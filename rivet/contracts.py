"""Deterministic checks for explicit deliverables, independent of model assertions."""

import ast
import json
import re
import uuid
from pathlib import PurePosixPath

from .gateway import Data, Failure, Reply
from .workspace import Denied, Root


def scope_of(text: str) -> str:
    hits = re.findall(
        r"(?i)\b(?:outside(?: of)?|(?:inside|within|in) (?:a |the )?(?:new )?(?:directory|folder)(?: called| named)?|(?:create|make) (?:a )?(?:new )?(?:directory|folder)(?: called| named)?)\s+[\x60'\"]?([\w-]+(?:/[\w-]+)*)/(?=[\s.\x60'\"]|$)",
        text,
    )
    hits.extend(
        re.findall(
            r"(?i)\b(?:outside(?: of)?|(?:new )?(?:directory|folder) (?:called|named))\s+[`'\"]?([\w-]+(?:/[\w-]+)*)[`'\"]?[.]?\s*(?:\n|$)",
            text,
        )
    )
    if len(set(hits)) > 1:
        raise Failure("Conflicting target directories. Specify one workspace boundary.")
    return hits[0] if hits else ""


def qualify(scope: str, path: str) -> str:
    return scope + "/" + path if scope and not path.startswith(scope + "/") else path


def complete_plan(scope: str, text: str, files: list[Data]) -> None:
    if not scope:
        return
    for entry in files:
        entry["path"] = qualify(scope, entry["path"])
    for name, action in re.findall(
        r"(?im)^\s*[-*]\s+\x60?([\w/-]+\.(?:py|md|toml|js|ts))\x60?\s+(?:for|to|[-:])\s+(.+)$",
        text,
    ):
        path = qualify(scope, name)
        if not any(f["path"] == path for f in files):
            files.append(dict(path=path, action=action[:160]))


def validate_project(root: Root, text: str, staged: dict[str, str]) -> None:
    if (
        not text
        or re.search(r"(?i)\b(?:stubs?|skeleton|placeholders?)\b", text)
        and not re.search(r"(?i)\b(?:no|without) placeholders?", text)
    ):
        return
    for path, source in staged.items():
        if not path.endswith(".py"):
            continue
        tree = ast.parse(source)
        if not tree.body and PurePosixPath(path).name != "__init__.py":
            raise Denied(
                f"{path} contains only comments or whitespace. Implement the file."
            )
        functions = [
            n
            for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        for fn in functions:
            body = [
                n
                for n in fn.body
                if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))
            ]
            if (
                not body
                or all(isinstance(n, ast.Pass) for n in body)
                or (
                    len(body) == 1
                    and isinstance(body[0], ast.Raise)
                    and "NotImplementedError" in ast.unparse(body[0])
                )
            ):
                raise Denied(
                    f"{path}:{fn.lineno} implement {fn.name} instead of a placeholder"
                )
        if not PurePosixPath(path).name.startswith("test_"):
            continue
        tests = [f for f in functions if f.name.startswith("test")]
        count = re.search(
            r"(?i)at least (\d{1,4}) (?:meaningful )?(?:unit )?tests", text
        )
        if (
            count
            and len(tests) < int(count[1])
            and len(set(re.findall(r"test_\w+\.py", text))) <= 1
        ):
            raise Denied(f"{path} needs {count[1]} tests, found {len(tests)}")
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert) and isinstance(node.test, ast.Constant):
                raise Denied(
                    f"{path}:{node.lineno} assert an observed value, not a constant"
                )
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "assertRaises"
            ):
                raise Denied("Use with self.assertRaises in a unittest.TestCase")
        for imp in tree.body:
            if not isinstance(imp, ast.Import):
                continue
            for alias in imp.names:
                module = str(PurePosixPath(path).with_name(alias.name + ".py"))
                try:
                    code = staged[module] if module in staged else root.read(module)
                except (OSError, Denied):
                    continue
                try:
                    mod = ast.parse(code)
                except SyntaxError:
                    continue
                exports = {getattr(n, "name", "") for n in mod.body}
                if "__getattr__" in exports or any(
                    isinstance(n, (ast.ImportFrom, ast.Assign, ast.AnnAssign))
                    for n in mod.body
                ):
                    continue
                for call in ast.walk(tree):
                    if (
                        isinstance(call, ast.Call)
                        and isinstance(call.func, ast.Attribute)
                        and isinstance(call.func.value, ast.Name)
                        and call.func.value.id == (alias.asname or alias.name)
                        and call.func.attr not in exports
                    ):
                        raise Denied(
                            f"{module} has no {call.func.attr}. Available definitions: {sorted(exports)[:20]}"
                        )


def api_summary(seen: dict[str, str], *, include_classes: bool = True) -> str:
    definitions = []
    for path, source in list(seen.items())[-6:]:
        if not path.endswith(".py") or len(source) > 30000:
            continue
        try:
            tree = ast.parse(source)
        except (ValueError, SyntaxError, RecursionError):
            continue
        for node in tree.body:
            if include_classes and isinstance(node, ast.ClassDef):
                name = f"{PurePosixPath(path).stem}.{node.name}"
                for method in node.body:
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        label = (
                            name
                            if method.name == "__init__"
                            else name + "." + method.name
                        )
                        args = [
                            a.arg
                            for a in method.args.args
                            if a.arg not in {"self", "cls"}
                        ]
                        definitions.append(f"{label}({','.join(args)})")
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                params = [a.arg for a in node.args.args]
                definitions.append(
                    f"{PurePosixPath(path).stem}.{node.name}({','.join(params)})"
                )
    return (
        (" Existing Python signatures (data): " + ", ".join(definitions)[:500])
        if definitions
        else ""
    )


def verification(text: str) -> Reply:
    runner = (
        "unittest"
        if re.search(r"(?i)unittest|only (?:its |the )?standard library", text)
        and "pytest" not in text.lower()
        else "pytest"
    )
    args = ["-m", runner] + (["discover", "-v"] if runner == "unittest" else ["-q"])
    return Reply(
        calls=[
            dict(
                id=uuid.uuid4().hex,
                type="function",
                function=dict(
                    name="run_command",
                    arguments=json.dumps(
                        dict(program="python3", args=args, verify=True)
                    ),
                ),
            )
        ]
    )
