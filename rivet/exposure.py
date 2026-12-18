"""Select an initial working set once per user turn. Permissions stay in Registry."""

import re

from .gateway import Data
from .tools import Empty, Registry

READ = {"list_files", "read_file", "search_files"}
EDIT = {"write_file", "edit_file", "run_command"}


class Exposure:
    def __init__(self, registry: Registry, request: str, full: bool):
        self.registry = registry
        self.available = set(registry.entries)
        text = request.strip().lower()
        if full:
            self.names = self.available.copy()
        elif re.fullmatch(r"(?:hello|hey|hi|thanks|thank you)[!.? ]*", text):
            self.names = set()
        else:
            self.names = READ.copy()
            if not re.match(
                r"(?:please )?(?:find|locate|search|read|show|list|explain|inspect|summarize|describe|where|what)\b",
                text,
            ) or re.search(
                r"\b(?:implement|change|fix|create|add|write|edit|refactor|modify|patch|update)\b",
                text,
            ):
                self.names.update(EDIT)
            if re.search(r"\b(?:run|test|tests|build|execute|verify|pytest)\b", text):
                self.names.add("run_command")
            if re.search(
                r"\b(?:project|structure|dependencies|framework|repository overview)\b",
                text,
            ):
                self.names.add("project_info")
            for tool, words in {
                "web_search": "web|online|internet|research|web_search|look up|latest documentation",
                "batch_write": "batch_write|batch|multiple files|files|scaffold|across files|multi-file|bulk|build|implement|create|refactor",
                "batch_edit": "batch|batch_edit|multiple files|across files|refactor|bulk|multi-file",
                "git_inspect": "git|diff|commit|history|status",
                "delete_file": "delete|remove",
                "move_file": "move|rename",
                "update_plan": "plan|steps|milestones",
                "retrieve": "retrieve|index",
                "delegate": "delegate|reviewer|planner|tester|debugger|specialist",
            }.items():
                if re.search(rf"\b(?:{words})\b", text):
                    self.names.add(tool)
            if "batch_write" in self.names and not (
                self.names & EDIT or "batch" in text or "scaffold" in text
            ):
                self.names.discard("batch_write")
            self.names.intersection_update(self.available)
            if self.names != self.available:
                more = ", ".join(sorted(self.available - self.names))
                registry.add(
                    "load_tools",
                    "Expose remaining tools: " + more,
                    "read",
                    Empty,
                    self.expand,
                )
                self.names.add("load_tools")

    def expand(self) -> str:
        self.names = self.available.copy()
        return "Additional tools available next turn."

    def schemas(self, required: str, finish: bool) -> list[Data]:
        names = {required} if required else set() if finish else self.names
        schemas = self.registry.schemas(names)
        if required == "search_files":
            # A single-symbol lookup needs only the literal query. Leave general search intact.
            function = schemas[0]["function"]
            params = function["parameters"]
            return [
                {
                    "type": "function",
                    "function": {
                        **function,
                        "description": "Find literal text across project files",
                        "parameters": {
                            **params,
                            "properties": {"query": params["properties"]["query"]},
                        },
                    },
                }
            ]
        return schemas
