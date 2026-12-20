#!/usr/bin/env bash
# Run from a prepared Linux development checkout with the native SDK loaded.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
unset GROQ_API_KEY GEMINI_API_KEY FREEAI_API_KEY
export DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent-rivet-test
ruff check rivet tests benchmarks
ruff format --check rivet tests benchmarks
mypy rivet
python -m pytest -q tests
(cd desktop && npm run build && node tests/journey.mjs)
(cd desktop/src-tauri && cargo build --features custom-protocol --release --offline)
python -m build --wheel --no-isolation
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python -m venv "$scratch"
uv pip install --python "$scratch/bin/python" dist/rivet_runtime*.whl
"$scratch/bin/python" -I -c 'from rivet import worker, extensions, drafts'
app=$(python desktop/package_linux.py)
timeout 90 python desktop/test_bundle.py "$app"
desktop/archive-linux.sh "$app"
