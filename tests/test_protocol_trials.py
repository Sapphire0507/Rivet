from benchmarks.compare_trials import summarize
from benchmarks.protocols import matches


def test_code_shape():
    expected = "def double(x): return x * 2"
    assert matches("python", "def double(x):\n    return x*2", expected)
    for source in ("def double(", expected + "\nprint(1)", expected.replace("*", "+")):
        assert not matches("python", source, expected)
    assert not matches("lookup", "amber!", "amber")


def test_groups_include_failures():
    row = dict(
        model="test",
        protocol="json",
        tokens=8,
        recovery_steps=1,
        seconds=1,
        passed=True,
        fallback=False,
    )
    groups = list(
        summarize(
            [row] * 8
            + [
                dict(row, seconds=4),
                dict(row, seconds=10, passed=False),
                dict(row, task="python"),
            ]
        )
    )
    assert len(groups) == 2
    assert groups[0]["passes"] == 9
    assert groups[0]["p90_seconds"] == 4
    assert groups[0]["total_tokens"] == 80
    assert groups[1]["p90_seconds"] is None
