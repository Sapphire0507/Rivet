"""Phase routing for curated guidance. Only the existing registry executes tools."""

import json
import re
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING

from .gateway import Data, Failure
from .privacy import redact

if TYPE_CHECKING:
    from .local_steps import Creation
    from .memory import Store
    from .tools import Registry


@dataclass(frozen=True)
class Skill:
    name: str
    group: str
    trigger: str
    body: str


CATALOG = {
    s.name: s
    for s in (
        Skill(
            "implementation-plan",
            "Design",
            "Before a planned build",
            "Call plan_implementation first. Summarize the design in approach. List files in dependency order with relative paths and short descriptions. Include tests and docs when requested. No commands or code.",
        ),
        Skill(
            "todo",
            "Design",
            "While a checklist is open",
            "Complete the active checklist item first.",
        ),
        Skill(
            "explore",
            "Design",
            "Project inspection",
            "Locate entry points and dependencies. Cite observed paths and lines only.",
        ),
        Skill(
            "create-file",
            "Build",
            "Single file generation",
            "Return path and complete content as JSON. No markdown fences.",
        ),
        Skill(
            "batch-create",
            "Build",
            "Multiple files ready together",
            "JSON files=[{path,content}] in order. Preserve exact literal text.",
        ),
        Skill(
            "python",
            "Build",
            "Python module generation",
            "Match the Python API exactly. Include imports.",
        ),
        Skill(
            "unit-tests",
            "Build",
            "Test module generation",
            "Import the real implementation. Exercise normal and edge cases with meaningful assertions.",
        ),
        Skill(
            "syntax-repair",
            "Recover",
            "Compiler rejects a draft",
            "Correct the first reported syntax error and check surrounding delimiters and indentation. Return a complete replacement.",
        ),
        Skill(
            "debug",
            "Recover",
            "Failed check or invalid arguments",
            "Use the first diagnostic. Fix its cause, preserve passing behavior and avoid repeating the failed call.",
        ),
        Skill(
            "truncation-recovery",
            "Recover",
            "Output limit reached",
            "Regenerate concise complete source. Omit optional examples and commentary.",
        ),
        Skill(
            "verification",
            "Validate",
            "Ready to check changes",
            "Propose the requested test command as program and args from the workspace root. Set verify=true. Follow the requested runner.",
        ),
        Skill(
            "completion-review",
            "Validate",
            "Review after creation",
            "Compare delivered files to requirements. Report actual checks, unresolved failures and limitations.",
        ),
    )
}


def route(
    *,
    plan: bool = False,
    todos: bool = False,
    inspection: bool = False,
    path: str = "",
    batch: bool = False,
    tests: bool = False,
    check: bool = False,
    done: bool = False,
    failure: str = "",
    disabled: set[str] | None = None,
) -> list[str]:
    candidates = []
    if failure:
        candidates.append(
            {"syntax": "syntax-repair", "truncated": "truncation-recovery"}.get(
                failure, "debug"
            )
        )
    if plan:
        candidates.append("implementation-plan")
    elif path:
        candidates.append("batch-create" if batch else "create-file")
        if tests:
            candidates.append("unit-tests")
        elif path.endswith(".py"):
            candidates.append("python")
    elif check:
        candidates.append("verification")
    elif inspection:
        candidates.append("explore")
    elif done:
        candidates.append("completion-review")
    if todos and not plan and not done:
        candidates.append("todo")
    return [n for n in candidates if not disabled or n not in disabled][:3]


class Library:
    def __init__(self, store: "Store"):
        self.store = store
        self.disabled = set[str]()
        self.imports: dict[str, str] = {}
        for name, enabled, body in store.db.execute(
            "SELECT name,enabled,body FROM skill_settings WHERE root=?", (store.key,)
        ):
            if not enabled:
                self.disabled.add(name)
            if body:
                self.imports[name] = body

    def change(self, name: str, enabled: bool, body: str | None = None) -> None:
        if (
            not isinstance(name, str)
            or not re.fullmatch("[a-z0-9][a-z0-9_-]{0,59}", name)
            or type(enabled) is not bool
        ):
            raise Failure("Use a lowercase skill name and a valid switch")
        if body is not None:
            from .knowledge import skills

            if (
                name in CATALOG
                or name in self.imports
                or name in skills(self.store.root)
            ):
                raise Failure("Skill name already in use")
            if (
                not isinstance(body, str)
                or not body.strip()
                or len(body.encode()) > 8192
                or "\0" in body
            ):
                raise Failure("Choose a nonempty Markdown file up to 8 KiB")
            body = redact(body, self.store.root.cfg)
        elif name not in CATALOG and name not in self.imports:
            raise Failure("Unknown skill")
        with self.store.db:
            self.store.db.execute(
                """INSERT INTO skill_settings VALUES(?,?,?,?)
            ON CONFLICT(root,name) DO UPDATE SET enabled=excluded.enabled""",
                (self.store.key, name, enabled, body),
            )
        if body:
            self.imports[name] = body
        if enabled:
            self.disabled.discard(name)
        else:
            self.disabled.add(name)

    def view(self) -> list[Data]:
        rows: dict[str, Data] = {
            s.name: dict(
                **asdict(s),
                enabled=s.name not in self.disabled,
                turns=0,
                ok=0,
                failed=0,
                tokens=0,
            )
            for s in [
                *CATALOG.values(),
                *(
                    Skill(n, "Imported", f"Use @{n} at the start of a task", b)
                    for n, b in self.imports.items()
                ),
            ]
        }
        for (raw,) in self.store.db.execute(
            "SELECT json_extract(data,'$.events') FROM sessions WHERE root=? ORDER BY updated DESC LIMIT 50",
            (self.store.key,),
        ):
            for event in json.loads(raw or "[]"):
                for name in event.get("skills", []):
                    if name in rows:
                        row = rows[name]
                        row["turns"] += int("iteration" in event)
                        row["tokens"] += (event.get("usage") or {}).get(
                            "total_tokens"
                        ) or 0
                        if "tool" in event and "ok" in event:
                            row["ok" if event["ok"] else "failed"] += 1
        return list(rows.values())


def constrain_batch(schemas: list[Data], paths: list[str]) -> list[Data]:
    """Narrow Ollama's grammar without mutating the shared tool schema."""
    from copy import deepcopy

    focused = deepcopy(schemas)
    params = focused[0]["function"]["parameters"]
    files = params["properties"]["files"]
    if not 1 <= len(paths) <= files["maxItems"]:
        return schemas
    files.update(minItems=len(paths), maxItems=len(paths))
    fields = params["$defs"]["Write"]["properties"]
    fields["path"] = {"type": "string", "enum": paths}
    fields["content"]["minLength"] = 1
    return focused


def step_schemas(
    tools: "Registry",
    schemas: list[Data],
    creation: "Creation",
    group: int,
    active: list[str],
    *,
    local: bool,
    plan_first: bool,
    todos: bool,
) -> list[Data]:
    """Keep mandatory workflow gates even when optional skill guidance is off."""
    if plan_first:
        schemas = tools.schemas({"plan_implementation"})
    if todos:
        schemas = [t for t in schemas if t["function"]["name"] != "update_plan"]
    batching = group > 1
    if batching:
        schemas = tools.schemas({"batch_write"})
    elif creation.paths or creation.needs_check:
        schemas = tools.schemas({"write_file" if creation.paths else "run_command"})
    if creation.paths and not batching:
        schemas = creation.focus(schemas)
    elif creation.needs_check and not batching:
        schemas = creation.check_schema(schemas)
    if local and batching and "batch-create" in active:
        return constrain_batch(schemas, creation.paths[:group])
    return schemas
