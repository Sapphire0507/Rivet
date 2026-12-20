import asyncio
import inspect
import itertools
import json
import re
import shutil
import time
from collections.abc import Callable
from typing import Any

import regex
from pydantic import Field, ValidationError, field_validator

from .config import Strict
from .contracts import validate_project
from .gateway import Data
from .journal import Journal
from .privacy import redact
from .process import Command, command_environment, normalize_args, resolve_program, run
from .skills import Library
from .web_search import WebSearch, web_search
from .workspace import Denied, Root


def validate_source(path: str, content: str) -> None:
    if path.endswith(".py"):
        try:
            compile(content, path, "exec", dont_inherit=True)
        except SyntaxError as exc:
            raise Denied(
                f"Python syntax error in {path} at line {exc.lineno}, column {exc.offset}: {exc.msg}. Regenerate valid Python."
            ) from None
        except (RecursionError, ValueError, OverflowError):
            raise Denied("Invalid Python source") from None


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
    journal: Journal | None = None
    review: str = ""
    library: "Library | None" = None

    def __init__(
        self, root: Root, approve: Approval, stream: Callable[[str], None] | None = None
    ):
        self.scope = ""
        self.objective = ""
        self.root = root
        self.approve = approve
        self.stream = stream
        self.preview_bytes: int | None = None
        self.seen: dict[str, str] = {}
        self.masked: set[str] = set()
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
        if redact(text, self.root.cfg) != text:
            self.masked.add(path)
        else:
            self.masked.discard(path)
        if len(text.encode()) <= self.root.cfg.tools.output:
            self.seen[path] = text
        return text

    def write(self, path: str, content: str) -> str:
        if path in self.masked:
            raise Denied("Cannot replace a masked file")
        if (
            self.preview_bytes
            and len(self.seen.get(path, "").encode()) > self.preview_bytes
        ):
            raise Denied("Use edit_file for files with shortened previews")
        return self._tracked({path: content}, False)

    def _save(self, path: str, content: str) -> str:
        validate_project(self.root, self.objective, {path: content})
        result = self.root.write(path, content, self.seen.get(path))
        self.seen[path] = content
        self.changed.add(path)
        return result

    def edit(self, path: str, old: str, new: str) -> str:
        text = self.seen.get(path, "")
        if text.count(old) != 1:
            raise Denied("read file first and supply unique match")
        updated = text.replace(old, new)
        validate_source(path, updated)
        return self._tracked({path: updated}, False)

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
        for path, content in staged.items():
            validate_source(path, content)
        return self._tracked(staged, True)

    def batch_write(self, files: list[dict[str, str]]) -> str:
        staged: dict[str, str] = {}
        for entry in files:
            path, content = entry["path"], entry["content"]
            self.root.parts(path)
            if path in self.masked:
                raise Denied("Cannot replace a masked file")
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
        return self._tracked(staged, True)

    def _tracked(self, staged: dict[str, str], batch: bool) -> str:
        validate_project(self.root, self.objective, staged)
        from difflib import unified_diff

        preview = []
        for path, new in staged.items():
            old = self.seen.get(path, "")
            if len(old) + len(new) > 60000 or old.count("\n") + new.count("\n") > 1800:
                preview.append(f"{path} · diff too large. Review in Files.")
            else:
                preview.extend(
                    unified_diff(
                        old.splitlines(),
                        new.splitlines(),
                        fromfile="a/" + path,
                        tofile="b/" + path,
                        n=2,
                        lineterm="",
                    )
                )
            if len(preview) > 300:
                break
        review = redact("\n".join(preview), self.root.cfg)
        if len(review) > 12000 or len(preview) > 300:
            review = (
                "\n".join(review.splitlines()[:300])[:12000] + "\n… preview shortened"
            )
        key = self.journal.begin(self.seen, staged) if self.journal else ""
        try:
            result = (
                self._commit(staged)
                if batch
                else self._save(*next(iter(staged.items())))
            )
        except (OSError, ValueError) as exc:
            if self.journal and not str(exc).startswith("Partial batch"):
                self.journal.finish(key, "aborted")
            raise
        if self.journal:
            self.journal.finish(key, "committed")
        self.review = review
        return result

    def _commit(self, staged: dict[str, str]) -> str:
        validate_project(self.root, self.objective, staged)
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
        result = await run(
            self.root,
            c,
            self.stream,
            isolated=bool(self.scope)
            or self.root.cfg.security.isolation == "bubblewrap",
        )
        if c.verify and (
            re.search(r"Ran 0 tests?\b", str(result["stderr"]))
            or (
                result["status"] == 5
                and ("pytest" in c.args or c.program.endswith("/pytest"))
            )
        ):
            result["status"] = result["status"] or 1
            result["stderr"] = str(result["stderr"]) + " No tests discovered."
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
        inspected: list[str] = []
        ok = False
        invalid = name not in self.entries
        try:
            if name not in self.entries:
                raise Denied("unknown tool")
            _, permission, schema, handler = self.entries[name]
            if self.root.cfg.workspace.read_only and (
                permission != "read"
                or name in {"mcp_request", "delegate", "parallel_review"}
            ):
                raise Denied("Workspace is read only")
            args = schema.model_validate_json(raw).model_dump()
            if (
                name == "web_search"
                and redact(args["query"], self.root.cfg) != args["query"]
            ):
                raise Denied("Query contains credentials")
            isolated = (
                bool(self.scope) or self.root.cfg.security.isolation == "bubblewrap"
            )
            if self.scope and permission in {"modify", "destructive"}:
                for entry in args.get("files", args.get("edits", [args])):
                    for key in ("path", "destination"):
                        if key in entry:
                            self.root.parts(entry[key])
                            if not entry[key].startswith(self.scope + "/"):
                                raise Denied(
                                    "Outside permitted directory " + self.scope + "/"
                                )
            if name == "mcp_request" and args["server"] in self.root.cfg.mcp:
                config = self.root.cfg.mcp[args["server"]]
                if not config.enabled:
                    raise Denied("Disabled MCP server")
            if self.scope and name == "git_inspect":
                raise Denied("Git inspection unavailable in restricted mode")
            if name == "mcp_request" and redact(raw, self.root.cfg) != raw:
                raise Denied("Never send credentials to external tools")
            if self.scope and name == "delegate":
                raise Denied("Use read-only parallel_review for scoped tasks")
            if name == "run_command":
                if self.scope:
                    if args["cwd"] == ".":
                        args["cwd"] = self.scope
                    elif args["cwd"] != self.scope and not args["cwd"].startswith(
                        self.scope + "/"
                    ):
                        raise Denied("Command must stay in " + self.scope)
                if isolated and args["program"] in ("python", "python3"):
                    args["program"] = "/usr/bin/python3"
                try:
                    args["args"] = normalize_args(args["program"], args["args"])
                except ValueError:
                    raise Denied(
                        'Invalid mkdir arguments. Use program=mkdir and args=["-p","dir"] without shell operators.'
                    ) from None
                args["program"] = (
                    resolve_program(args["program"])
                    if not isolated
                    else args["program"]
                )
                if "/" not in args["program"] and not shutil.which(
                    args["program"],
                    path="/usr/bin:/bin" if isolated else command_environment()["PATH"],
                ):
                    raise Denied(
                        "Executable missing: "
                        + args["program"]
                        + ". Inspect available runtimes or choose another runner."
                    )
            if name in {"write_file", "batch_write"}:
                for entry in args.get("files", [args]):
                    self.root.parts(entry["path"])
                    if len(entry["content"].encode()) > self.root.cfg.tools.file_bytes:
                        raise Denied("file too large")
                    validate_source(entry["path"], entry["content"])
                validate_project(
                    self.root,
                    self.objective,
                    {
                        item["path"]: item["content"]
                        for item in args.get("files", [args])
                    },
                )
            if permission != "read":
                policy = getattr(self.root.cfg.security, permission)
                if (
                    permission == "command"
                    and self.root.cfg.security.network == "deny"
                    and not isolated
                ):
                    policy = "deny"
                if policy == "deny" or (
                    policy != "allow"
                    and not self.approve(
                        permission,
                        name,
                        dict(args, isolation="bubblewrap" if isolated else "host")
                        if name == "run_command"
                        else args,
                    )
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
            if self.objective and name in {
                "write_file",
                "edit_file",
                "batch_write",
                "batch_edit",
            }:
                paths = [
                    item["path"]
                    for item in args.get("files", args.get("edits", [args]))
                ]
                for path in paths:
                    if self.root.read(path) != self.seen.get(path):
                        raise Denied(
                            "Concurrent change detected after write. Read current file: "
                            + path
                        )
                    inspected.append(path)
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
        data = redact(result, self.root.cfg).encode()
        return dict(
            ok=ok,
            inspected=inspected,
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
