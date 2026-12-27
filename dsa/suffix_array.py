"""Suffix array and LCP array.

Classic ARIN-1108 string-indexing problem: sort every suffix of a text
once, then answer substring questions with binary search instead of
rescanning the text. Where KMP / Z-algorithm / Boyer-Moore search one
pattern in one pass, a suffix array is built once for a fixed text and
then finds any pattern in O(m log n), counts its occurrences, and --
with the LCP (longest common prefix) array -- also gives the longest
repeated substring and the number of distinct substrings.

Construction uses the doubling method: suffixes are first ranked by
their first character, then repeatedly re-ranked by the pair
(rank[i], rank[i + k]) for k = 1, 2, 4, ... Each round sorts by two
integer keys, so after O(log n) rounds every suffix has a unique rank
and the whole build costs O(n log^2 n) with plain sorting -- simple,
and easily fast enough for course-sized inputs.

The LCP array is built in O(n) with Kasai's algorithm: walking the
suffixes in text order, the LCP with the previous suffix in sorted
order can shrink by at most one per step, so the total number of
character comparisons stays linear.
"""

from bisect import bisect_left, bisect_right
from typing import List, Tuple


def build_suffix_array(s: str) -> List[int]:
    """Return the suffix array of ``s``.

    The result is the list of starting indices of ``s``'s suffixes in
    lexicographic order, e.g. ``build_suffix_array("banana")`` is
    ``[5, 3, 1, 0, 4, 2]`` ("a", "ana", "anana", "banana", "na",
    "nana"). The empty string gives ``[]``.
    """
    n = len(s)
    if n == 0:
        return []
    sa = list(range(n))
    rank = [ord(c) for c in s]
    tmp = [0] * n
    k = 1
    while True:
        # Sort by (rank[i], rank[i + k]); a suffix that ends before
        # i + k gets -1 so it sorts before any longer suffix sharing
        # the same prefix.
        sa.sort(key=lambda i: (rank[i], rank[i + k] if i + k < n else -1))
        tmp[sa[0]] = 0
        for pos in range(1, n):
            prev, cur = sa[pos - 1], sa[pos]
            prev_key = (rank[prev], rank[prev + k] if prev + k < n else -1)
            cur_key = (rank[cur], rank[cur + k] if cur + k < n else -1)
            tmp[cur] = tmp[prev] + (prev_key < cur_key)
        rank, tmp = tmp, rank
        if rank[sa[-1]] == n - 1:
            return sa
        k <<= 1


def build_lcp(s: str, sa: List[int] = None) -> List[int]:
    """Return the LCP array of ``s`` for suffix array ``sa``.

    ``lcp[i]`` is the length of the longest common prefix of the
    suffixes ``sa[i]`` and ``sa[i - 1]``; ``lcp[0]`` is 0 by
    convention. Builds the suffix array first if ``sa`` is not given.
    """
    n = len(s)
    if n == 0:
        return []
    if sa is None:
        sa = build_suffix_array(s)
    rank = [0] * n
    for pos, start in enumerate(sa):
        rank[start] = pos
    lcp = [0] * n
    h = 0
    for i in range(n):
        pos = rank[i]
        if pos == 0:
            continue
        j = sa[pos - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[pos] = h
        if h:
            h -= 1
    return lcp


class SuffixIndex:
    """Substring queries over a fixed text via its suffix array.

    Building costs O(n log^2 n); each query binary-searches the sorted
    suffixes, so ``find`` / ``count`` cost O(m log n) for a pattern of
    length m. Occurrences may overlap.
    """

    def __init__(self, text: str) -> None:
        self.text = text
        self.sa = build_suffix_array(text)
        self.lcp = build_lcp(text, self.sa)
        # Materialised suffixes keep the binary search a plain bisect;
        # fine for course-sized texts, and it makes the ordering the
        # array encodes directly inspectable.
        self._suffixes = [text[i:] for i in self.sa]

    def _range(self, pattern: str) -> Tuple[int, int]:
        """Half-open range of suffix-array positions starting with
        ``pattern``."""
        if not pattern:
            return 0, len(self.sa)
        lo = bisect_left(self._suffixes, pattern)
        # Every suffix starting with pattern sorts before pattern with
        # its last character bumped -- use the prefix upper bound.
        hi = bisect_left(self._suffixes, pattern[:-1] + chr(ord(pattern[-1]) + 1)) \
            if ord(pattern[-1]) < 0x10FFFF else len(self.sa)
        # The bumped bound can overshoot when pattern's last char is
        # followed in some suffix by a smaller char that still sorts
        # after pattern itself (e.g. pattern "ab", suffix "ab..."):
        # those suffixes do start with pattern, so they belong inside.
        # Suffixes in [lo, hi) that do not start with pattern would
        # have to sort >= pattern and < bumped bound without the
        # prefix, which is impossible: any string in that interval
        # shares pattern as a prefix.
        return lo, hi

    def find(self, pattern: str) -> List[int]:
        """Sorted starting indices of every occurrence of ``pattern``
        (overlapping included). The empty pattern matches everywhere,
        mirroring ``str.find`` stepping by one."""
        if not pattern:
            return list(range(len(self.text) + 1))
        lo, hi = self._range(pattern)
        return sorted(self.sa[lo:hi])

    def count(self, pattern: str) -> int:
        """Number of (possibly overlapping) occurrences of ``pattern``."""
        return len(self.find(pattern))

    def longest_repeated_substring(self) -> str:
        """Longest substring occurring at least twice (``""`` if none).

        That is exactly the longest LCP entry: the shared prefix of
        two neighbouring suffixes in sorted order. Ties go to the
        first such substring in sorted order.
        """
        if not self.lcp:
            return ""
        best = max(range(len(self.lcp)), key=lambda i: self.lcp[i])
        length = self.lcp[best]
        if length == 0:
            return ""
        start = self.sa[best]
        return self.text[start:start + length]

    def distinct_substrings(self) -> int:
        """Number of distinct substrings of the text.

        Each suffix contributes its prefixes; the ones already seen
        from the previous suffix in sorted order are exactly its LCP
        length, so the total is n(n+1)/2 - sum(lcp).
        """
        n = len(self.text)
        return n * (n + 1) // 2 - sum(self.lcp)
