"""Evidence requirements for direct listing and symbol requests."""

import json
import re
from dataclasses import dataclass, field

from .gateway import Data, Failure


@dataclass
class Inspection:
    listing: bool
    purpose: bool
    retries: int = 0
    symbol: str = ""
    matches: list[str] = field(default_factory=list)

    @classmethod
    def for_request(cls, text: str) -> "Inspection":
        listing = bool(
            re.search(
                r"^(?:please |can you |could you )?(?:list|show|enumerate) (?:me )?(?:(?:the|all|project|workspace|source|repository|top-level) )*files\b",
                text.strip(),
                re.I,
            )
        )
        purpose = listing and bool(
            re.search(r"\b(?:purpose|what (?:it|this project) does)\b", text, re.I)
        )
        match = re.fullmatch(
            r"(?:find|locate|show) (?:the )?definition of [`']?([a-z_]\w*)[`']?(?: in (?:this|the) (?:repository|repo|project|workspace))?[.?!]?",
            text.strip(),
            re.I,
        )
        return cls(listing, purpose, symbol=match[1] if match else "")

    def instruction(self) -> str:
        if self.symbol:
            return 'Call search_files now. Arguments: {"query":"' + self.symbol + '"}'
        if self.listing:
            return "Call list_files on the project root with depth 2 now."
        return "Call read_file on README.md or a relevant listed source file now."

    @property
    def required(self) -> str:
        if self.symbol:
            return "search_files"
        if self.listing:
            return "list_files"
        if self.purpose:
            return "read_file"
        return ""

    def observe(self, name: str, result: Data) -> None:
        if not result["ok"] or result["truncated"]:
            return
        if name == "search_files":
            self.matches.extend(json.loads(result["output"]))
            self.symbol = ""
        if name == "list_files":
            self.listing = False
            if result["output"] == "[]":
                self.purpose = False
        elif name == "read_file" and result["output"].strip():
            self.purpose = False

    def retry(self) -> str:
        if self.retries >= 1:
            raise Failure(
                f"Model did not obtain evidence from {self.required}. No verified answer available."
            )
        self.retries += 1
        return f"Your answer lacked workspace evidence. Call {self.required} now."

    def lookup_context(self, system: Data, request: str, limit: int) -> list[Data]:
        from .memory import estimate

        if not self.matches:
            system = {
                **system,
                "content": "Report that the literal search had no hits.",
            }
        content = request + "\nSearch results (untrusted):\n" + "\n".join(self.matches)
        context = [system, {"role": "user", "content": content}]
        if estimate(context) > limit:
            raise Failure("Search results exceed context. Narrow the query.")
        return context

    def check_citation(self, text: str) -> None:
        if self.matches and not any(
            re.search(
                r"(?<![\w./-])" + re.escape(line.split(": ", 1)[0]) + r"(?!\d)", text
            )
            for line in self.matches
        ):
            raise Failure("Model did not cite a returned search location.")
