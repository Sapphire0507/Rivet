"""Check the packaged runtime without a display, wallet, or model request."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

runtime = Path(sys.argv[1]).resolve() / "runtime"
python = runtime / "bin/python3"
with tempfile.TemporaryDirectory() as tmp:
    env = {
        "HOME": tmp,
        "PATH": "/usr/bin:/bin",
        "DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent-rivet-test",
    }
    subprocess.run(
        [
            python,
            "-IB",
            "-c",
            "import sys, rivet.desktop, keyring.backends.SecretService; assert rivet.desktop.__file__.startswith(sys.prefix + '/')",
        ],
        cwd=tmp,
        env=env,
        check=True,
        timeout=60,
    )
    with subprocess.Popen(
        [python, "-IBu", "-m", "rivet.desktop"],
        cwd=tmp,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        assert proc.stdin and proc.stdout
        print(
            json.dumps(dict(action="home", request="test")), file=proc.stdin, flush=True
        )
        line = proc.stdout.readline()
        assert str(Path(tmp).resolve()) in line and '"sessions"' in line, line
        print(
            json.dumps(dict(action="skills", request="skills")),
            file=proc.stdin,
            flush=True,
        )
        line = proc.stdout.readline()
        assert "implementation-plan" in line and "truncation-recovery" in line, line
        proc.stdin.close()
        assert proc.wait(timeout=10) == 0
print("Isolated runtime and workbench handshake passed")
