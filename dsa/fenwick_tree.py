"""Fenwick tree (binary indexed tree): prefix sums in O(log n).

Classic ARIN-1108 data-structure problem: an array that keeps
changing, where we repeatedly ask for the sum of a prefix -- or any
interval, since ``sum(lo, hi) == prefix(hi) - prefix(lo)``. A plain
prefix-sum array answers in O(1) but an update costs O(n); scanning
makes updates O(1) and queries O(n). A Fenwick tree splits the
difference: both cost O(log n), with a much smaller constant and
far less code than a segment tree.

The trick is the lowest set bit. Internally the tree is 1-indexed,
and cell ``i`` stores the sum of the ``lowbit(i) = i & -i`` values
ending at ``i``. Adding a delta at position ``i`` touches cells
``i, i + lowbit(i), ...``; a prefix sum walks the other way,
``i, i - lowbit(i), ...``, collecting O(log n) cells either way.

When every value is non-negative, the same structure also supports
order statistics: ``find_kth(k)`` finds the smallest index whose
prefix sum reaches ``k`` by binary lifting over the tree array,
still O(log n) -- the operation behind "k-th one in a binary array"
and dynamic frequency tables.

Ranges are half-open, ``[lo, hi)``, like Python slices. Building
from a list is O(n) (each cell pushed into its parent once);
updates and queries are O(log n); storage is O(n).
"""

from typing import List, Sequence

Number = float  # ints work too; annotations stay loose on purpose


class FenwickTree:
    """Point updates, prefix/range sums, and find-by-prefix-sum.

    >>> tree = FenwickTree([5, 2, 8, 1, 9])
    >>> tree.prefix_sum(3)
    15
    >>> tree.range_sum(1, 4)
    11
    >>> tree.add(3, 10)
    >>> tree.to_list()
    [5, 2, 8, 11, 9]
    >>> tree.find_kth(16)
    3
    """

    def __init__(self, values: Sequence[Number]) -> None:
        self._n = len(values)
        # 1-indexed cells; _tree[0] is unused padding.
        self._tree: List[Number] = [0] * (self._n + 1)
        for i, value in enumerate(values, start=1):
            self._tree[i] += value
            parent = i + (i & -i)
            if parent <= self._n:
                self._tree[parent] += self._tree[i]

    def __len__(self) -> int:
        return self._n

    def __repr__(self) -> str:
        return f"FenwickTree({self.to_list()!r})"

    # -- updates -----------------------------------------------------

    def add(self, index: int, delta: Number) -> None:
        """Add ``delta`` to the value at ``index``. O(log n)."""
        self._check_index(index)
        i = index + 1
        while i <= self._n:
            self._tree[i] += delta
            i += i & -i

    def set(self, index: int, value: Number) -> None:
        """Assign ``value`` at ``index``, whatever it was. O(log n)."""
        self.add(index, value - self.point_query(index))

    # -- queries -----------------------------------------------------

    def prefix_sum(self, hi: int) -> Number:
        """Sum of ``values[:hi]`` -- the first ``hi`` values. O(log n)."""
        if not 0 <= hi <= self._n:
            raise IndexError(f"prefix end {hi} out of range for size {self._n}")
        total: Number = 0
        i = hi
        while i > 0:
            total += self._tree[i]
            i -= i & -i
        return total

    def range_sum(self, lo: int, hi: int) -> Number:
        """Sum of ``values[lo:hi]``. O(log n)."""
        if not 0 <= lo <= hi <= self._n:
            raise IndexError(
                f"range [{lo}, {hi}) out of range for size {self._n}"
            )
        return self.prefix_sum(hi) - self.prefix_sum(lo)

    def point_query(self, index: int) -> Number:
        """Current value at ``index``. O(log n)."""
        self._check_index(index)
        return self.range_sum(index, index + 1)

    def total(self) -> Number:
        """Sum of every value. O(log n)."""
        return self.prefix_sum(self._n)

    def find_kth(self, k: Number) -> int:
        """Smallest index whose prefix sum (inclusive) reaches ``k``.

        Requires every value to be non-negative and
        ``0 < k <= total()``; raises ``ValueError`` otherwise.
        Binary lifting over the tree cells: O(log n).
        """
        if k <= 0 or k > self.total():
            raise ValueError(f"k={k} outside (0, total={self.total()}]")
        index = 0  # largest position known to have prefix sum < k
        step = 1 << self._n.bit_length()  # highest power of two > n
        while step:
            nxt = index + step
            if nxt <= self._n and self._tree[nxt] < k:
                k -= self._tree[nxt]
                index = nxt
            step //= 2
        # index is 0-based count of skipped values, so it is also the
        # 0-based position of the answer.
        return index

    def to_list(self) -> List[Number]:
        """Materialise the current values. O(n log n)."""
        return [self.point_query(i) for i in range(self._n)]

    # -- helpers -----------------------------------------------------

    def _check_index(self, index: int) -> None:
        if not 0 <= index < self._n:
            raise IndexError(f"index {index} out of range for size {self._n}")
