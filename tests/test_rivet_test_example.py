import pytest
from rivet_test_example import is_palindrome


@pytest.mark.parametrize(
    "input_str,expected",
    [
        ("radar", True),
        ("level", True),
        ("hello", False),
        ("Racecar", False),  # case-sensitive
        ("A man a plan a canal Panama", False),  # spaces considered
    ],
)
def test_is_palindrome(input_str, expected):
    assert is_palindrome(input_str) == expected
