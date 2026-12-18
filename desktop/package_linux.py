"""Stage Rivet with a relocatable uv CPython and only its runtime dependencies."""

import shutil
import sys
import tempfile
import tomllib
from importlib.metadata import distribution
from pathlib import Path

from packaging.requirements import Requirement

here = Path(__file__).resolve().parent
root = here.parent
stage = here / "dist-linux"
stage.mkdir(exist_ok=True)
app = Path(tempfile.mkdtemp(dir=stage)) / "rivet"
runtime = app / "runtime"
base = Path(sys.base_prefix)
version = f"python{sys.version_info.major}.{sys.version_info.minor}"
stdlib = runtime / "lib" / version
site = stdlib / "site-packages"
if not (base / "BUILD").is_file():
    sys.exit("Build with a virtual environment based on uv-managed CPython.")
(runtime / "bin").mkdir(parents=True)
shutil.copy2(base / "bin" / version, runtime / "bin/python3")
shutil.copytree(
    base / "lib" / version,
    stdlib,
    ignore=shutil.ignore_patterns(
        "site-packages", "__pycache__", "test", "idlelib", "ensurepip"
    ),
)
for lib in (base / "lib").glob("*.so*"):
    shutil.copy2(lib, runtime / "lib", follow_symlinks=False)
project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
pending = list(project["dependencies"])
seen = set()
while pending:
    req = Requirement(pending.pop())
    if req.marker and not req.marker.evaluate():
        continue
    dist = distribution(req.name)
    if dist.version not in req.specifier:
        sys.exit(f"Dependency mismatch for {req}")
    if dist.name in seen:
        continue
    seen.add(dist.name)
    pending.extend(dist.requires or [])
    for f in dist.files or []:
        if (
            ".." in f.parts
            or f.is_absolute()
            or f.suffix == ".pyc"
            or f.name == "direct_url.json"
        ):
            continue
        dest = site / f
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dist.locate_file(f), dest)
(site / "rivet").mkdir(parents=True)
for f in (root / "rivet").iterdir():
    if f.suffix in (".py", ".toml"):
        shutil.copy2(f, site / "rivet")
shutil.copy2(here / "src-tauri/icons/icon.png", app / "rivet.png")
shutil.copy2(here / "install-linux.sh", app / "install.sh")
print(app)
