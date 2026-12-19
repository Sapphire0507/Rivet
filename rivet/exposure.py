"""Select an initial working set once per user turn. Permissions stay in Registry."""

import re

from pydantic import Field

from .config import Strict
from .gateway import Data
from .tools import Registry
from .workspace import Denied


class Selection(Strict):
    names: list[str] = Field(default_factory=list, max_length=4)
    unload: bool = False


class Lookup(Strict):
    query: str = Field(max_length=80)


READ = {"list_files", "read_file", "search_files"}
EDIT = {"write_file", "edit_file", "run_command"}


class Exposure:
    def __init__(self, registry: Registry, request: str, full: bool):
        self.registry = registry
        self.available = set(registry.entries)
        self.requested = ""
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
                "record_hypothesis": "hypothesis|hypotheses|diagnose",
                "record_decision": "record decision|justify|decisions",
                "get_project_map": "project map|symbols|imports|dependencies",
                "get_diagnostics": "syntax|diagnostics|syntaxerror",
                "get_project_instructions": "project instructions|contributing",
                "inspect_hardware": "hardware|memory available|ram|cpu",
                "list_skills": "skill|skills",
                "load_skill": "skill|skills",
                "search_memory": "recall|remember|memory",
                "save_memory": "remember|save memory",
                "ask_user": "ask|clarify|ambiguous|unsure|clarification|conflicting",
                "web_search": "web|online|internet|research|web_search|look up|latest documentation",
                "batch_write": "batch_write|batch|multiple files|files|scaffold|across files|multi-file|bulk|build|implement|create|refactor",
                "batch_edit": "batch|batch_edit|multiple files|across files|refactor|bulk|multi-file",
                "git_inspect": "git|diff|commit|history|status",
                "delete_file": "delete|remove",
                "move_file": "move|rename",
                "update_plan": "plan|steps|milestones",
                "retrieve": "retrieve|index",
                "parallel_review": "parallel|concurrent|specialists",
                "mcp_request": "mcp|external tools",
                "revise_memory": "correct memory|invalidate|revise memory",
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
                registry.add(
                    "load_tools",
                    "Enable up to four named tools or set unload=true. Discover via search_tools.",
                    "read",
                    Selection,
                    self.expand,
                )
                registry.add(
                    "search_tools",
                    "Find tools by keyword or name",
                    "read",
                    Lookup,
                    self.search,
                )
                self.names.update({"load_tools", "search_tools"})

    def search(self, query: str) -> Data:
        words = re.findall(r"[a-z0-9]+", query.lower())
        return {
            name: {
                "description": self.registry.entries[name][0],
                "permission": self.registry.entries[name][1],
                "loaded": name in self.names,
            }
            for name in sorted(self.available)
            if all(
                w in (name + " " + self.registry.entries[name][0]).lower()
                for w in words
            )
        }

    def expand(self, names: list[str], unload: bool = False) -> str:
        if not names and self.requested:
            names = [self.requested]
        if not names:
            return "Supply names from search_tools."
        if set(names) - self.available:
            raise Denied("Unknown tool. Search by keyword first.")
        if unload:
            self.names.difference_update(names)
            return "Unloaded " + ", ".join(names)
        self.names.update(names)
        return "Loaded " + ", ".join(names)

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
