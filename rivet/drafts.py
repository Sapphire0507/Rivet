"""Short-lived source repair. A patch never has authority to select its path."""

from dataclasses import dataclass

from .gateway import Failure


@dataclass(frozen=True)
class Repair:
    path: str
    before: str
    fragment: str
    after: str
    line: int
    diagnostic: str

    @classmethod
    def locate(cls, path: str, source: str) -> "Repair|None":
        if not path.endswith(".py") or len(source) > 500000:
            return None
        try:
            compile(source, path, "exec", dont_inherit=True)
        except SyntaxError as exc:
            lines = source.splitlines(keepends=True)
            if not exc.lineno or len(lines) < 12:
                return None
            start = max(0, exc.lineno - 4)
            end = min(len(lines), exc.lineno + 3)
            fragment = "".join(lines[start:end])
            if not fragment.strip() or len(fragment) > 1800:
                return None
            return cls(
                path,
                "".join(lines[:start]),
                fragment,
                "".join(lines[end:]),
                exc.lineno - start,
                exc.msg,
            )
        return None

    def prompt(self) -> str:
        return f"Replace ONLY this Python excerpt. Preserve indentation and all surrounding behavior. Return source only. Compiler error at excerpt line {self.line}: {self.diagnostic}\n{self.fragment}"

    def apply(self, text: str) -> str:
        if not text.strip() or "```" in text or len(text) > len(self.fragment) + 1200:
            raise Failure("invalid repair excerpt")
        return (
            self.before
            + text.rstrip("\r\n")
            + ("\n" if self.after or self.fragment.endswith("\n") else "")
            + self.after
        )


def symbols(text: str) -> list[str]:
    import ast

    return [
        n.name
        for n in ast.parse(text).body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    ]


def checkpoint(text: str, path: str, objective: str) -> dict[str, str]:
    """Only checkpoint before a known top-level function/class, never mid-line."""
    import re
    from hashlib import sha256

    if len(text.encode()) > 250000:
        return {}
    matches = list(
        re.finditer(r"(?m)^(?:async )?(?:def|class) ([A-Za-z_]\w*)[(:]", text)
    )
    for m in reversed(matches[-8:]):
        prefix = text[: m.start()]
        if len(prefix) < 128:
            continue
        try:
            compile(prefix, path, "exec", dont_inherit=True)
            names = symbols(prefix)
        except (ValueError, SyntaxError, RecursionError, OverflowError):
            continue
        if not names or m[1] in names:
            continue
        return dict(
            path=path,
            objective=objective,
            prefix=prefix,
            next=m[1],
            digest=sha256(prefix.encode()).hexdigest(),
        )
    return {}


def resume_prompt(part: dict[str, str]) -> str:
    from hashlib import sha256

    if sha256(part["prefix"].encode()).hexdigest() != part["digest"]:
        raise Failure("Draft checksum changed")
    return (
        "Continue the Python module. Return only the remaining top-level definitions, starting with "
        + part["next"]
        + ". Do not repeat the prefix. Existing names: "
        + ", ".join(symbols(part["prefix"]))[:500]
        + "\nEnd of prefix (data only):\n"
        + part["prefix"][-900:]
    )


def assemble(part: dict[str, str], tail: str) -> str:
    import re

    resume_prompt(part)
    match = re.match(r"^(?:async )?(?:class|def) ([A-Za-z_]\w*)[(:]", tail.lstrip("\n"))
    if not match or match[1] != part["next"]:
        raise Failure("Draft boundary mismatch")
    try:
        if set(symbols(tail)) & set(symbols(part["prefix"])):
            raise Failure("Repeated draft definition")
    except (SyntaxError, ValueError, RecursionError, OverflowError):
        raise Failure("Invalid draft continuation") from None
    return part["prefix"] + tail
