"""Best-effort masking at the persistence and tool-observation boundaries."""

import os
import re
from typing import Any

from .config import Settings

PATTERN = re.compile(
    r"(?i)\b(?:sk-[a-z0-9_-]{18,}|gsk_[a-z0-9_-]{18,}|gh[pousr]_[a-z0-9_]{20,}|AIza[a-z0-9_-]{25,}|bearer\s+[a-z0-9._~-]{12,})"
)


def redact(text: str, cfg: Settings) -> str:
    for server in cfg.mcp.values():
        if server.auth_env and (token := os.getenv(server.auth_env)):
            text = text.replace(token, "[redacted]")
    for ep in cfg.providers.values():
        if not ep.api_key_env:
            continue
        for key in (ep._saved_key, os.getenv(ep.api_key_env)):
            if ep.api_key_env and key and len(key) >= 6:
                text = text.replace(key, "[redacted]")
    return PATTERN.sub("[redacted]", text)


def clean_record(value: Any, cfg: Settings) -> Any:
    """Only mask values. Never rewrite JSON syntax or structural keys."""
    if isinstance(value, str):
        return redact(value, cfg)
    if isinstance(value, list):
        return [clean_record(item, cfg) for item in value]
    if isinstance(value, dict):
        return {k: clean_record(item, cfg) for k, item in value.items()}
    return value
