from test_agent import Script, calls

from rivet.config import load
from rivet.evaluate import trial
from rivet.gateway import Reply


async def test_eval() -> None:
    cfg = load()
    result = await trial(
        cfg, "local17", "locate", Script(Reply("calc.py:1")), lambda *_: False
    )
    assert result["success"] and result["model"] == "qwen3:1.7b"
    script = Script(
        calls(
            (
                "plan_implementation",
                '{"approach":"Inspect calc and add double","files":[{"path":"calc.py","action":"Define double"}]}',
            )
        ),
        calls(("read_file", '{"path":"calc.py"}')),
        calls(
            (
                "edit_file",
                '{"path":"calc.py","old":"def total","new":"def double(n): return 2*n\\n\\ndef total"}',
            )
        ),
        Reply("done"),
    )
    result = await trial(cfg, "local4", "feature", script, lambda *_: True)
    assert result["test_pass"] and result["success"]
