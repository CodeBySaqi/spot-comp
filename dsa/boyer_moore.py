"""Boyer-Moore string search.

Classic ARIN-1108 string-matching problem: find every occurrence of a
pattern inside a text. Where KMP scans left to right and Rabin-Karp
hashes every window, Boyer-Moore compares right to left inside each
window, so a mismatch near the end of the pattern lets the whole
window be skipped at once. Two precomputed rules decide how far the
pattern slides after a mismatch:

- Bad character: the mismatching text character is looked up in the
  pattern. If it occurs earlier in the pattern, the pattern slides so
  that its last occurrence of that character lines up with it; if it
  never occurs in the pattern, the whole window is skipped.
- Good suffix: the part of the pattern that already matched is used
  too. The pattern slides so that the matched suffix lines up with
  its next occurrence earlier in the pattern, or, failing that, so
  that a prefix of the pattern lines up with a suffix of the matched
  part.

Both tables cost O(n + m) to build. The search then inspects far
fewer than n * m characters on ordinary text, which is why
Boyer-Moore is the fastest of the three string searches in this repo
in practice, even though its textbook worst case is O(n * m).
"""

from typing import Dict, List


def bad_character_table(pattern: str) -> Dict[str, int]:
    """Rightmost index of every character in ``pattern``.

    Later occurrences overwrite earlier ones, so each character maps
    to its last position. Characters absent from the pattern are
    simply missing from the table.
    """
    table: Dict[str, int] = {}
    for i, ch in enumerate(pattern):
        table[ch] = i
    return table


def good_suffix_table(pattern: str) -> List[int]:
    """Shift to apply for each mismatch position.

    ``table[j]`` is how far the pattern slides right when the suffix
    ``pattern[j + 1:]`` matched and ``pattern[j]`` did not.
    ``table[0]`` is the shift after a full match, which is what makes
    overlapping occurrences (e.g. "AAA" in "AAAA") still be found.
    """
    m = len(pattern)
    if m == 0:
        return []

    # suff[i]: length of the longest suffix of pattern[:i + 1] that is
    # also a suffix of the whole pattern. Built right to left with the
    # same border-tracking trick the Z-algorithm uses, so it costs
    # O(m) instead of O(m ** 2).
    suff = [0] * m
    suff[m - 1] = m
    g = m - 1
    f = 0
    for i in range(m - 2, -1, -1):
        if i > g and suff[i + m - 1 - f] < i - g:
            suff[i] = suff[i + m - 1 - f]
        else:
            if i < g:
                g = i
            f = i
            while g >= 0 and pattern[g] == pattern[g + m - 1 - f]:
                g -= 1
            suff[i] = f - g

    # Every shift starts at m (slide the whole pattern past) and is
    # tightened by the two cases below.
    good = [m] * m
    # Case 1: a prefix of the pattern matches a suffix of the matched
    # part. For every border-length prefix, all positions whose
    # matched suffix is at most that long may shift by that much.
    j = 0
    for i in range(m - 1, -1, -1):
        if suff[i] == i + 1:
            while j < m - 1 - i:
                if good[j] == m:
                    good[j] = m - 1 - i
                j += 1
    # Case 2: the matched suffix re-occurs earlier in the pattern.
    # The shift lines that earlier occurrence up with the matched part.
    for i in range(m - 1):
        good[m - 1 - suff[i]] = m - 1 - i
    return good


def boyer_moore_search(text: str, pattern: str) -> List[int]:
    """Return the start index of every occurrence of ``pattern`` in ``text``.

    Overlapping occurrences are all reported. An empty pattern matches
    at every position, including the one past the last character.
    """
    if not pattern:
        return list(range(len(text) + 1))
    n, m = len(text), len(pattern)
    if m > n:
        return []

    bad = bad_character_table(pattern)
    good = good_suffix_table(pattern)

    matches: List[int] = []
    s = 0  # start of the current window
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            matches.append(s)
            s += good[0]
        else:
            # The further of the two rules wins; the max with 1 is a
            # safety net so the window always moves forward.
            bad_shift = j - bad.get(text[s + j], -1)
            s += max(bad_shift, good[j], 1)
    return matches


def boyer_moore_contains(text: str, pattern: str) -> bool:
    """Return True if ``pattern`` occurs anywhere in ``text``."""
    return bool(boyer_moore_search(text, pattern))
