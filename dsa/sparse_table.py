"""Sparse table: O(1) range minimum/maximum queries on a static array.

Classic ARIN-1108 data-structure problem: the array never changes,
but we ask "what is the smallest value in ``a[lo:hi]``?" many times.
Scanning each range is O(n) per query; a segment tree answers in
O(log n) but also pays for updates we never make. A sparse table
precomputes the answer for every interval whose length is a power of
two -- ``st[k][i]`` is the minimum of the ``2**k`` values starting at
``i`` -- in O(n log n) time and space.

A query then overlaps two precomputed blocks: with ``k`` the largest
power of two that fits in the range, ``min(st[k][lo],
st[k][hi - 2**k])`` covers ``[lo, hi)`` exactly, because the two
blocks overlap in the middle and ``min`` does not care that the
overlap is counted twice. That idempotence is the whole trick, and
also the limitation: the same overlap would double-count a sum, so
sparse tables only work for idempotent operations (min, max, gcd,
bitwise AND/OR) -- sums belong to the Fenwick tree, updates to the
segment tree.

Ranges are half-open, ``[lo, hi)``, like Python slices. Building is
O(n log n); queries are O(1); storage is O(n log n). The input is
copied, so later mutation of the caller's list cannot corrupt it.
"""

from math import gcd
from typing import Callable, List, Sequence

Number = float  # ints work too; annotations stay loose on purpose


class SparseTable:
    """Static range queries for an idempotent operation (min by default).

    ``op`` must satisfy ``op(x, x) == x`` (min, max, gcd, ``a & b``,
    ``a | b``) because query blocks overlap. It is the caller's job
    to pass such an operation; a non-idempotent one silently returns
    wrong answers on ranges that are not a power-of-two length.
    """

    def __init__(
        self,
        values: Sequence[Number],
        op: Callable[[Number, Number], Number] = min,
    ) -> None:
        self._op = op
        self._n = len(values)
        # logs[i] = floor(log2(i)) for i >= 1, precomputed so queries
        # never call math.log2 (slow, and float rounding bites at
        # exact powers of two).
        self._logs = [0] * (self._n + 1)
        for i in range(2, self._n + 1):
            self._logs[i] = self._logs[i // 2] + 1
        # st[k] has n - 2**k + 1 entries; st[0] is the array itself.
        self._st: List[List[Number]] = [list(values)]
        k = 1
        while (1 << k) <= self._n:
            prev = self._st[k - 1]
            step = 1 << (k - 1)
            self._st.append(
                [op(prev[i], prev[i + step]) for i in range(self._n - (1 << k) + 1)]
            )
            k += 1

    def __len__(self) -> int:
        return self._n

    def query(self, lo: int, hi: int) -> Number:
        """Return ``op`` folded over ``values[lo:hi]`` in O(1).

        Raises ``ValueError`` for an empty range (there is no identity
        element to return for an arbitrary ``op``) and ``IndexError``
        for a range outside the array.
        """
        if not 0 <= lo <= hi <= self._n:
            raise IndexError(f"range [{lo}, {hi}) outside array of length {self._n}")
        if lo == hi:
            raise ValueError("empty range has no minimum/maximum")
        k = self._logs[hi - lo]
        block = 1 << k
        return self._op(self._st[k][lo], self._st[k][hi - block])

    def argmin(self, lo: int, hi: int) -> int:
        """Index of the smallest value in ``[lo, hi)``; first one on ties.

        Only meaningful when ``op`` is ``min`` (the default). Uses a
        parallel table of indices built lazily on first use, so plain
        value queries never pay for it.
        """
        if not 0 <= lo <= hi <= self._n:
            raise IndexError(f"range [{lo}, {hi}) outside array of length {self._n}")
        if lo == hi:
            raise ValueError("empty range has no minimum")
        if getattr(self, "_argmin_st", None) is None:
            values = self._st[0]
            table: List[List[int]] = [list(range(self._n))]
            k = 1
            while (1 << k) <= self._n:
                prev = table[k - 1]
                step = 1 << (k - 1)
                row = []
                for i in range(self._n - (1 << k) + 1):
                    a, b = prev[i], prev[i + step]
                    row.append(a if values[a] <= values[b] else b)
                table.append(row)
                k += 1
            self._argmin_st = table
        k = self._logs[hi - lo]
        block = 1 << k
        a = self._argmin_st[k][lo]
        b = self._argmin_st[k][hi - block]
        values = self._st[0]
        if values[a] < values[b] or (values[a] == values[b] and a < b):
            return a
        return b


def range_minimum(values: Sequence[Number], lo: int, hi: int) -> Number:
    """One-shot minimum of ``values[lo:hi]`` via a fresh sparse table.

    Only worth it when the same array will be queried again -- for a
    single query, ``min(values[lo:hi])`` is faster. Provided so the
    module has the same function-plus-class shape as its neighbours.
    """
    return SparseTable(values).query(lo, hi)


def range_gcd(values: Sequence[int], lo: int, hi: int) -> int:
    """One-shot gcd of ``values[lo:hi]``; gcd is idempotent, so the
    overlapping-block trick applies exactly as it does for min."""
    return SparseTable(values, op=gcd).query(lo, hi)
