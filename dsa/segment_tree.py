"""Segment tree: range queries and range updates in O(log n).

Classic ARIN-1108 data-structure problem: an array that keeps
changing, where we repeatedly ask questions about a whole interval
-- its sum, its minimum, its maximum. Scanning the interval each
time costs O(n) per question, and a prefix-sum array answers sums
in O(1) but breaks the moment a value changes. A segment tree
splits the array in half recursively; every node stores the
aggregate (sum / min / max) of its segment, so any interval can be
covered by O(log n) nodes and any update only has to refresh the
O(log n) nodes on the path back to the root.

Range *additions* ("add 5 to everything from index 3 to 9") are
handled with lazy propagation: when a node's segment lies fully
inside the update range, we adjust its aggregates in place and
remember a pending ``lazy`` tag instead of visiting its children.
The tag is pushed down only when a later operation needs to go
deeper, which keeps range adds at O(log n) too.

Ranges are half-open, ``[lo, hi)``, like Python slices: ``lo`` is
included, ``hi`` is not, and ``lo == hi`` is an empty range.
Building from a list is O(n); every query and update is O(log n);
storage is O(n) (the classic 4n arrays).
"""

from typing import List, Sequence

Number = float  # ints work too; annotations stay loose on purpose


class SegmentTree:
    """Range sum / min / max with point assignment and range add.

    >>> tree = SegmentTree([5, 2, 8, 1, 9])
    >>> tree.range_sum(0, 5)
    25
    >>> tree.range_min(1, 4)
    1
    >>> tree.range_add(0, 3, 10)
    >>> tree.to_list()
    [15, 12, 18, 1, 9]
    """

    def __init__(self, values: Sequence[Number]) -> None:
        self._n = len(values)
        size = 4 * max(self._n, 1)
        self._sum: List[Number] = [0] * size
        self._min: List[Number] = [0] * size
        self._max: List[Number] = [0] * size
        self._lazy: List[Number] = [0] * size
        if self._n:
            self._build(1, 0, self._n, list(values))

    def __len__(self) -> int:
        return self._n

    def __repr__(self) -> str:
        return f"SegmentTree({self.to_list()!r})"

    # -- construction ------------------------------------------------

    def _build(self, node: int, lo: int, hi: int, values: List[Number]) -> None:
        if hi - lo == 1:
            self._sum[node] = self._min[node] = self._max[node] = values[lo]
            return
        mid = (lo + hi) // 2
        self._build(node * 2, lo, mid, values)
        self._build(node * 2 + 1, mid, hi, values)
        self._pull(node)

    def _pull(self, node: int) -> None:
        """Refresh a node's aggregates from its two children."""
        left, right = node * 2, node * 2 + 1
        self._sum[node] = self._sum[left] + self._sum[right]
        self._min[node] = min(self._min[left], self._min[right])
        self._max[node] = max(self._max[left], self._max[right])

    def _apply(self, node: int, lo: int, hi: int, delta: Number) -> None:
        """Add ``delta`` to a whole segment without visiting children."""
        self._sum[node] += delta * (hi - lo)
        self._min[node] += delta
        self._max[node] += delta
        self._lazy[node] += delta

    def _push(self, node: int, lo: int, hi: int) -> None:
        """Pass a pending lazy tag down to the children."""
        pending = self._lazy[node]
        if pending and hi - lo > 1:
            mid = (lo + hi) // 2
            self._apply(node * 2, lo, mid, pending)
            self._apply(node * 2 + 1, mid, hi, pending)
        self._lazy[node] = 0

    # -- validation ----------------------------------------------------

    def _check_range(self, lo: int, hi: int) -> None:
        if not 0 <= lo <= hi <= self._n:
            raise IndexError(
                f"range [{lo}, {hi}) out of bounds for length {self._n}"
            )

    def _check_index(self, index: int) -> None:
        if not 0 <= index < self._n:
            raise IndexError(
                f"index {index} out of bounds for length {self._n}"
            )

    # -- updates -------------------------------------------------------

    def range_add(self, lo: int, hi: int, delta: Number) -> None:
        """Add ``delta`` to every element in ``[lo, hi)``. O(log n)."""
        self._check_range(lo, hi)
        if lo < hi and delta:
            self._range_add(1, 0, self._n, lo, hi, delta)

    def _range_add(
        self, node: int, lo: int, hi: int, qlo: int, qhi: int, delta: Number
    ) -> None:
        if qlo <= lo and hi <= qhi:
            self._apply(node, lo, hi, delta)
            return
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        if qlo < mid:
            self._range_add(node * 2, lo, mid, qlo, qhi, delta)
        if qhi > mid:
            self._range_add(node * 2 + 1, mid, hi, qlo, qhi, delta)
        self._pull(node)

    def point_update(self, index: int, value: Number) -> None:
        """Set the element at ``index`` to ``value``. O(log n)."""
        self._check_index(index)
        self._point_update(1, 0, self._n, index, value)

    def _point_update(
        self, node: int, lo: int, hi: int, index: int, value: Number
    ) -> None:
        if hi - lo == 1:
            self._sum[node] = self._min[node] = self._max[node] = value
            self._lazy[node] = 0
            return
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        if index < mid:
            self._point_update(node * 2, lo, mid, index, value)
        else:
            self._point_update(node * 2 + 1, mid, hi, index, value)
        self._pull(node)

    # -- queries -------------------------------------------------------

    def _query(self, lo: int, hi: int, kind: str) -> Number:
        self._check_range(lo, hi)
        if lo == hi:
            if kind == "sum":
                return 0
            raise ValueError(f"{kind} of an empty range is undefined")
        return self._query_node(1, 0, self._n, lo, hi, kind)

    def _query_node(
        self, node: int, lo: int, hi: int, qlo: int, qhi: int, kind: str
    ) -> Number:
        if qlo <= lo and hi <= qhi:
            return {
                "sum": self._sum,
                "min": self._min,
                "max": self._max,
            }[kind][node]
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        parts = []
        if qlo < mid:
            parts.append(self._query_node(node * 2, lo, mid, qlo, qhi, kind))
        if qhi > mid:
            parts.append(
                self._query_node(node * 2 + 1, mid, hi, qlo, qhi, kind)
            )
        if kind == "sum":
            return sum(parts)
        return min(parts) if kind == "min" else max(parts)

    def range_sum(self, lo: int, hi: int) -> Number:
        """Sum of ``[lo, hi)``; an empty range sums to 0. O(log n)."""
        return self._query(lo, hi, "sum")

    def range_min(self, lo: int, hi: int) -> Number:
        """Minimum of ``[lo, hi)``; empty ranges raise. O(log n)."""
        return self._query(lo, hi, "min")

    def range_max(self, lo: int, hi: int) -> Number:
        """Maximum of ``[lo, hi)``; empty ranges raise. O(log n)."""
        return self._query(lo, hi, "max")

    def point_query(self, index: int) -> Number:
        """Current value at ``index``. O(log n)."""
        self._check_index(index)
        return self._query(index, index + 1, "sum")

    def to_list(self) -> List[Number]:
        """The current array contents, in order. O(n log n)."""
        return [self.point_query(i) for i in range(self._n)]
