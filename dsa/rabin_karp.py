"""Rabin-Karp string search.

Classic ARIN-1108 string-matching problem: find every occurrence of a
pattern inside a text. The naive scan compares the pattern character by
character at every position, which costs O(n * m) in the worst case.
Rabin-Karp hashes every length-m window of the text instead, and slides
the window in O(1) per step with a rolling hash: the hash of the next
window is computed from the previous one by dropping the leftmost
character, shifting, and adding the new rightmost character. Only
windows whose hash matches the pattern's hash are compared character
by character, so the search runs in O(n + m) average time.

A hash match is never trusted on its own: every candidate window is
verified by direct comparison, so a hash collision can slow the search
down but can never report a false match.
"""

from typing import List

_BASE = 257
_MOD = 1_000_000_007


def rolling_hash(s: str, base: int = _BASE, mod: int = _MOD) -> int:
    """Polynomial hash of ``s``: ``ord(s[0]) * base**(n-1) + ... + ord(s[-1])``.

    Computed left to right so each step is one multiply and one add,
    all taken modulo ``mod`` to keep the numbers small.
    """
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % mod
    return h


def rabin_karp_search(text: str, pattern: str) -> List[int]:
    """Return the start index of every occurrence of ``pattern`` in ``text``.

    Overlapping occurrences are all reported. An empty pattern matches
    at every position, including the one past the last character.
    """
    if not pattern:
        return list(range(len(text) + 1))
    n, m = len(text), len(pattern)
    if m > n:
        return []

    pattern_hash = rolling_hash(pattern)
    window_hash = rolling_hash(text[:m])
    highest_power = pow(_BASE, m - 1, _MOD)  # base**(m-1), for dropping a char

    matches: List[int] = []
    for i in range(n - m + 1):
        if window_hash == pattern_hash and text[i : i + m] == pattern:
            matches.append(i)
        if i < n - m:
            # Slide the window one step right: drop text[i], shift the
            # rest up by one place, add text[i + m].
            window_hash = (
                (window_hash - ord(text[i]) * highest_power) * _BASE
                + ord(text[i + m])
            ) % _MOD
    return matches


def rabin_karp_contains(text: str, pattern: str) -> bool:
    """Return True if ``pattern`` occurs anywhere in ``text``."""
    return bool(rabin_karp_search(text, pattern))
