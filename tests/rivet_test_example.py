"""Case-sensitive palindrome fixture for the example test shipped with Rivet."""


def is_palindrome(text: str) -> bool:
    return text == text[::-1]
