"""Allowlisted offline diagnostic archive, no model messages or workspace strings."""

import json
import os
import platform
import shutil
import sqlite3
import sys
import zipfile
from pathlib import Path

from .config import Settings
from .gateway import Data


def bundle(path: Path, cfg: Settings) -> None:
    details: Data = dict(
        schema=1,
        os=platform.system(),
        python=list(sys.version_info[:3]),
        sqlite=sqlite3.sqlite_version,
        cpu_count=os.cpu_count(),
        bubblewrap=bool(shutil.which("bwrap")),
        isolation=cfg.security.isolation,
        providers=len(cfg.providers),
        enabled_servers=sum(s.enabled for s in cfg.mcp.values()),
    )
    history = Path(cfg.session.database).expanduser()
    if history.is_file():
        db = sqlite3.connect(history.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            details["schema_version"] = db.execute("pragma user_version").fetchone()[0]
            details["database_ok"] = (
                db.execute("pragma quick_check").fetchone()[0] == "ok"
            )
            details["sessions"] = db.execute(
                "select count(*) from sessions"
            ).fetchone()[0]
        finally:
            db.close()
    with (
        os.fdopen(
            os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"
        ) as f,
        zipfile.ZipFile(f, "w") as z,
    ):
        z.writestr("diagnostics.json", json.dumps(details, indent=2))
