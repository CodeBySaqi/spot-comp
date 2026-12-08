"""Z-algorithm string search.

Classic ARIN-1108 string-matching problem: find every occurrence of a
pattern inside a text. Where KMP scans left to right with a failure
table and Boyer-Moore skips windows right to left, the Z-algorithm
precomputes one array and then reads the answer straight off it.

The Z-function of a string ``s`` is the array ``z`` where ``z[i]`` is
the length of the longest prefix of ``s`` that also starts at ``s[i]``.
It is built in O(n) with a single left-to-right pass that keeps the
rightmost window ``[l, r]`` matched so far: inside that window the
answer is copied from the matching prefix position, and only the part
past ``r`` is compared character by character, so each position is
examined at most once.

To search, the pattern and the text are joined with a separator
character that occurs in neither (``pattern + sep + text``) and the
Z-function of the joined string is computed. Every position ``i`` in
the text part with ``z[i] >= len(pattern)`` is a full match, so the
whole search costs O(n + m) and finds overlapping occurrences for
free.
"""

from typing import List


def z_function(s: str) -> List[int]:
    """Return the Z-array of ``s``.

    ``z[0]`` is 0 by convention. For ``i > 0``, ``z[i]`` is the length
    of the longest prefix of ``s`` that matches the substring starting
    at ``i``. Runs in O(len(s)) time.
    """
    n = len(s)
    z = [0] * n
    l = r = 0  # rightmost window [l, r] matched so far
    for i in range(1, n):
        if i <= r:
            # Inside the window: the answer is at most the remaining
            # window length, and at most what the prefix position knew.
            z[i] = min(r - i + 1, z[i - l])
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] - 1 > r:
            l, r = i, i + z[i] - 1
    return z


def _separator(pattern: str, text: str) -> str:
    """Return a character that occurs in neither string.

    The separator keeps matches from spanning the pattern/text
    boundary in the joined string. Control characters are tried
    first because ordinary text almost never contains them.
    """
    for candidate in ("\x00", "\x01", "\x02", "#", "$", "|", "~"):
        if candidate not in pattern and candidate not in text:
            return candidate
    raise ValueError("no separator character available")


def z_search(text: str, pattern: str) -> List[int]:
    """Return the start index of every occurrence of ``pattern`` in ``text``.

    Overlapping occurrences are all reported. An empty pattern matches
    at every position, including the one past the last character.
    """
    if not pattern:
        return list(range(len(text) + 1))
    if len(pattern) > len(text):
        return []

    combined = pattern + _separator(pattern, text) + text
    z = z_function(combined)
    m = len(pattern)
    return [i - m - 1 for i in range(m + 1, len(combined)) if z[i] >= m]


def z_contains(text: str, pattern: str) -> bool:
    """Return True if ``pattern`` occurs anywhere in ``text``."""
    return bool(z_search(text, pattern))
