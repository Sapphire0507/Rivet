import asyncio
import inspect
import itertools
import json
import time
from collections.abc import Callable
from typing import Any

import regex
from pydantic import Field, ValidationError, field_validator

from .config import Strict
from .gateway import Data
from .process import Command, normalize_args, resolve_program, run
from .web_search import WebSearch, web_search
from .workspace import Denied, Root


class File(Strict):
    path: str


class Listing(Strict):
    @field_validator("path")
    @classmethod
    def root_marker(cls, value: str) -> str:
        # Accept padded dot markers only for this read-only operation.
        return "." if value.strip() == "." else value

    path: str = "."
    depth: int = Field(default=1, ge=1, le=20)


class Search(Strict):
    query: str = Field(max_length=500)
    path: str = "."
    pattern: str = "*"
    is_regex: bool = False


class Write(File):
    content: str = Field(min_length=0)


class BatchWrite(Strict):
    files: list[Write] = Field(min_length=1, max_length=24)


class Edit(File):
    old: str
    new: str = Field(min_length=0)


class Batch(Strict):
    edits: list[Edit] = Field(min_length=1, max_length=24)


class Move(File):
    destination: str


class Empty(Strict):
    pass


type Approval = Callable[[str, str, Data], bool]
type Handler = Callable[..., Any]


class Registry:
    def __init__(
        self, root: Root, approve: Approval, stream: Callable[[str], None] | None = None
    ):
        self.root = root
        self.approve = approve
        self.stream = stream
        self.preview_bytes: int | None = None
        self.seen: dict[str, str] = {}
        self.changed: set[str] = set()
        self.checks: list[Data] = []
        self._schemas: dict[str, Data] = {}
        self.entries: dict[str, tuple[str, str, type[Strict], Handler]] = {}
        self.add(
            "list_files", "List paths and byte sizes", "read", Listing, self.listing
        )
        self.add(
            "read_file", "Read UTF-8 before changing a file", "read", File, self.read
        )
        self.add(
            "search_files",
            "Find lines by literal or regex",
            "read",
            Search,
            root.search,
        )
        self.add(
            "write_file",
            "Create or replace a previously read file",
            "modify",
            Write,
            self.write,
        )
        self.add(
            "edit_file",
            "Replace exactly one occurrence after reading",
            "modify",
            Edit,
            self.edit,
        )
        self.add(
            "batch_write",
            "Create or replace up to 24 files. Provide files=[{path,content}] with full contents. Read existing files first.",
            "modify",
            BatchWrite,
            self.batch_write,
        )
        self.add(
            "batch_edit",
            "Apply ordered unique replacements to previously read files. Each edit needs path, old, new.",
            "modify",
            Batch,
            self.batch,
        )
        self.add(
            "web_search",
            "Search public web via DuckDuckGo or Stack Overflow. Use public queries only. Cite returned URLs.",
            "network",
            WebSearch,
            web_search,
        )
        self.add("move_file", "Move to an unused path", "modify", Move, self.change)
        self.add("delete_file", "Delete one file", "destructive", File, self.change)
        self.add(
            "run_command",
            'Run on host. One argument per entry, e.g. program=mkdir args=["-p","dir"]. Set verify for tests or builds',
            "command",
            Command,
            self.command,
        )

    def add(
        self,
        name: str,
        description: str,
        permission: str,
        schema: type[Strict],
        handler: Handler,
    ) -> None:
        if name in self.entries:
            raise ValueError("duplicate tool")
        self.entries[name] = (description, permission, schema, handler)

    def schemas(self, names: set[str] | None = None) -> list[Data]:
        selected = []
        for name, (desc, _, schema, _) in self.entries.items():
            if names is not None and name not in names:
                continue
            if name not in self._schemas:
                parameters = schema.model_json_schema()
                strip_titles(parameters)
                self._schemas[name] = {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": desc,
                        "parameters": parameters,
                    },
                }
            selected.append(self._schemas[name])
        return selected

    def listing(self, path: str, depth: int) -> list[tuple[str, int]]:
        return [
            (p, s.st_size)
            for p, s in itertools.islice(
                self.root.walk(path, depth), self.root.cfg.tools.results
            )
        ]

    def read(self, path: str) -> str:
        text = self.root.read(path)
        if len(text.encode()) <= self.root.cfg.tools.output:
            self.seen[path] = text
        return text

    def write(self, path: str, content: str) -> str:
        if (
            self.preview_bytes
            and len(self.seen.get(path, "").encode()) > self.preview_bytes
        ):
            raise Denied("Use edit_file for files with shortened previews")
        return self._save(path, content)

    def _save(self, path: str, content: str) -> str:
        result = self.root.write(path, content, self.seen.get(path))
        self.seen[path] = content
        self.changed.add(path)
        return result

    def edit(self, path: str, old: str, new: str) -> str:
        text = self.seen.get(path, "")
        if text.count(old) != 1:
            raise Denied("read file first and supply unique match")
        return self._save(path, text.replace(old, new))

    def batch(self, edits: list[dict[str, str]]) -> str:
        staged: dict[str, str] = {}
        for i, edit in enumerate(edits, 1):
            path, old, new = edit["path"], edit["old"], edit["new"]
            if path not in staged:
                if path not in self.seen or self.root.read(path) != self.seen[path]:
                    raise Denied(f"Read current file first: {path}")
                staged[path] = self.seen[path]
            if staged[path].count(old) != 1:
                raise Denied(
                    f"Edit {i} in {path} needs one exact match. No changes applied."
                )
            updated = staged[path].replace(old, new, 1)
            if (
                len(updated.encode()) > self.root.cfg.tools.file_bytes
                or "\x00" in updated
                or "PRIVATE KEY-----" in updated
            ):
                raise Denied("Invalid batch content")
            staged[path] = updated
        return self._commit(staged)

    def batch_write(self, files: list[dict[str, str]]) -> str:
        staged: dict[str, str] = {}
        for entry in files:
            path, content = entry["path"], entry["content"]
            self.root.parts(path)
            if any(
                path == other
                or path.startswith(other + "/")
                or other.startswith(path + "/")
                for other in staged
            ):
                raise Denied(f"Duplicate or conflicting file path: {path}")
            if (
                len(content.encode()) > self.root.cfg.tools.file_bytes
                or "\x00" in content
                or "PRIVATE KEY-----" in content
            ):
                raise Denied(f"Invalid batch content: {path}")
            try:
                current = self.root.read(path)
            except FileNotFoundError:
                current = None
            if current != self.seen.get(path):
                raise Denied(f"Read current file before replacing: {path}")
            if (
                current
                and self.preview_bytes
                and len(current.encode()) > self.preview_bytes
            ):
                raise Denied(f"Use batch_edit for shortened previews: {path}")
            staged[path] = content
        return self._commit(staged)

    def _commit(self, staged: dict[str, str]) -> str:
        original = {path: self.seen.get(path) for path in staged}
        previous = self.changed.copy()
        saved: list[str] = []
        try:
            for path, content in staged.items():
                if content != original[path]:
                    self._save(path, content)
                    saved.append(path)
        except (OSError, ValueError) as exc:
            remaining = []
            for path in reversed(saved):
                try:
                    previous_text = original[path]
                    if previous_text is None:
                        self.root.rollback_creation(path, staged[path])
                        self.seen.pop(path, None)
                    else:
                        self._save(path, previous_text)
                    if path not in previous:
                        self.changed.discard(path)
                except (OSError, ValueError):
                    remaining.append(path)
            if remaining:
                if self.checks:
                    self.checks[-1]["stale"] = True
                raise Denied("Partial batch. Inspect: " + ", ".join(remaining)) from exc
            raise Denied(
                "Batch stopped. No batch changes remain. Re-read files."
            ) from exc
        if not saved:
            raise Denied("No changes requested")
        if self.checks:
            self.checks[-1]["stale"] = True
        return "Saved: " + ", ".join(saved)

    def change(self, path: str, destination: str | None = None) -> str:
        result = self.root.change(path, destination)
        self.changed.add(path)
        self.seen.pop(path, None)
        if destination:
            self.changed.add(destination)
        return result

    async def command(self, **kwargs: Any) -> Data:
        c = Command(**kwargs)
        if self.checks:
            self.checks[-1]["stale"] = True
        result = await run(self.root, c, self.stream)
        self.seen.clear()
        if c.verify:
            self.checks.append(
                {
                    "program": c.program,
                    "args": c.args,
                    "status": result["status"],
                    "timeout": result["timeout"],
                }
            )
        return result

    async def dispatch(self, name: str, raw: str) -> Data:
        start = time.monotonic()
        ok = False
        invalid = name not in self.entries
        try:
            if name not in self.entries:
                raise Denied("unknown tool")
            _, permission, schema, handler = self.entries[name]
            args = schema.model_validate_json(raw).model_dump()
            if name == "run_command":
                try:
                    args["args"] = normalize_args(args["program"], args["args"])
                except ValueError:
                    raise Denied(
                        'Invalid mkdir arguments. Use program=mkdir and args=["-p","dir"] without shell operators.'
                    ) from None
                args["program"] = resolve_program(args["program"])
            if permission != "read":
                policy = getattr(self.root.cfg.security, permission)
                if permission == "command" and self.root.cfg.security.network == "deny":
                    policy = "deny"
                if policy == "deny" or (
                    policy != "allow" and not self.approve(permission, name, args)
                ):
                    raise Denied("rejected")
            if inspect.iscoroutinefunction(handler):
                value = await handler(**args)
            else:
                task = asyncio.create_task(asyncio.to_thread(handler, **args))
                try:
                    value = await asyncio.shield(task)
                except asyncio.CancelledError:
                    await task
                    raise
            ok = name != "run_command" or (
                value["status"] == 0 and not value["timeout"]
            )
            result = (
                json.dumps(value, ensure_ascii=False)
                if not isinstance(value, str)
                else value
            )
        except ValidationError as e:
            invalid = True
            result = "invalid arguments: " + str(
                [x["loc"] for x in e.errors(include_input=False)]
            )
        except Denied as e:
            result = str(e)
        except (OSError, ValueError, regex.error, OverflowError) as e:
            result = type(e).__name__
        limit = self.root.cfg.tools.output
        data = result.encode()
        return dict(
            ok=ok,
            invalid=invalid,
            output=data[:limit].decode(errors="ignore"),
            truncated=len(data) > limit,
            seconds=time.monotonic() - start,
        )


def strip_titles(node: Data) -> None:
    # Keep field names (including a field literally named title) and validation constraints.
    node.pop("title", None)
    for key in ("properties", "$defs"):
        for field in node.get(key, {}).values():
            strip_titles(field)
    if isinstance(node.get("items"), dict):
        strip_titles(node["items"])
    for item in node.get("anyOf", []):
        strip_titles(item)
