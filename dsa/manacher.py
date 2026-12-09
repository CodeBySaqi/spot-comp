"""Manacher's algorithm: longest palindromic substring in linear time.

Classic ARIN-1108 string problem: find the longest substring of ``s``
that reads the same forwards and backwards. The naive check tries
every centre and expands outwards, which is O(n^2) on a string like
``"aaaa..."``. Manacher's algorithm keeps it O(n) by reusing work
across symmetric centres.

For every centre the algorithm stores a radius: ``d1[i]`` is how many
odd-length palindromes are centred at ``i`` (so the longest one spans
``s[i - d1[i] + 1 : i + d1[i]]``), and ``d2[i]`` is how many
even-length palindromes are centred between ``i - 1`` and ``i``. While
scanning left to right it remembers the rightmost palindrome ``[l, r]``
seen so far. A new centre inside that window mirrors a centre on the
left, so its radius starts from the mirrored value (clipped to the
window edge) and only the part past ``r`` is compared character by
character. Each comparison that succeeds pushes ``r`` one step right,
so the total work stays linear.

The same two radius arrays answer the other natural questions for
free: the longest palindromic substring is the widest radius, and the
number of palindromic substrings is just the sum of all radii.
"""

from typing import List, Tuple


def manacher_radii(s: str) -> Tuple[List[int], List[int]]:
    """Return the odd and even palindrome radii of ``s``.

    ``d1[i]`` counts the odd-length palindromes centred at ``i`` and
    ``d2[i]`` counts the even-length palindromes centred between
    ``i - 1`` and ``i``. Both run in O(len(s)) time.
    """
    n = len(s)

    # Odd-length palindromes, one centre per character.
    d1 = [0] * n
    l = r = -1  # rightmost odd palindrome [l, r] seen so far
    for i in range(n):
        # Mirror of i across the centre of [l, r], clipped to the edge.
        k = 1 if i > r else min(d1[l + r - i], r - i + 1)
        while i - k >= 0 and i + k < n and s[i - k] == s[i + k]:
            k += 1
        d1[i] = k
        if i + k - 1 > r:
            l, r = i - k + 1, i + k - 1

    # Even-length palindromes, one centre between each pair.
    d2 = [0] * n
    l = r = -1  # rightmost even palindrome [l, r] seen so far
    for i in range(n):
        k = 0 if i > r else min(d2[l + r - i + 1], r - i + 1)
        while i - k - 1 >= 0 and i + k < n and s[i - k - 1] == s[i + k]:
            k += 1
        d2[i] = k
        if i + k - 1 > r:
            l, r = i - k, i + k - 1

    return d1, d2


def longest_palindromic_substring(s: str) -> str:
    """Return the longest palindromic substring of ``s``.

    Ties are broken by the leftmost occurrence. An empty string
    returns an empty string.
    """
    if not s:
        return ""

    d1, d2 = manacher_radii(s)
    best_start, best_len = 0, 1

    for i, k in enumerate(d1):
        if 2 * k - 1 > best_len:
            best_len = 2 * k - 1
            best_start = i - k + 1
    for i, k in enumerate(d2):
        if 2 * k > best_len:
            best_len = 2 * k
            best_start = i - k

    return s[best_start:best_start + best_len]


def count_palindromic_substrings(s: str) -> int:
    """Return how many (possibly overlapping) palindromic substrings ``s`` has.

    Every radius counts one palindrome per length, so the answer is
    the sum of both radius arrays.
    """
    d1, d2 = manacher_radii(s)
    return sum(d1) + sum(d2)
