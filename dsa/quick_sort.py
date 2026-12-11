"""Quick sort: O(n log n) average sorting by partitioning.

Classic ARIN-1108 sorting problem, and the natural companion to
merge sort: instead of splitting blindly in half and merging, pick
a pivot value and rearrange the list so everything smaller sits
left of it and everything larger sits right. The pivot is then in
its final place, and the two sides are sorted independently. No
auxiliary buffer is needed, which is why quick sort is usually the
fastest comparison sort in practice despite an O(n^2) worst case.

Two choices keep the worst case away in practice:

- The pivot is the median of the first, middle and last elements,
  so already-sorted (or reverse-sorted) input splits near the
  middle instead of peeling off one element at a time.
- Partitioning is three-way (Dutch national flag): elements equal
  to the pivot form their own middle band and are excluded from
  both recursive sides, so input with many duplicates stays fast
  instead of degenerating.

Unlike merge sort, quick sort is not stable: equal items may change
their relative order. The recursion is written as an explicit stack
that always continues on the smaller side first, so the stack depth
stays O(log n) even on unlucky splits.

Two entry points share the same partition logic:

- ``quick_sort`` returns a new sorted list and leaves the input
  untouched, in the style of ``sorted()``.
- ``quick_sort_inplace`` sorts the list it is given, using only the
  partition swaps and the explicit stack.
"""

from typing import Callable, List, Optional, Sequence, Tuple, TypeVar

T = TypeVar("T")


def _median_of_three(a, b, c):
    """Return the median of three values (the pivot choice)."""
    if a < b:
        if b < c:
            return b
        return c if a < c else a
    if a < c:
        return a
    return c if b < c else b


def partition3(
    items: List[T],
    lo: int,
    hi: int,
    key: Optional[Callable[[T], object]] = None,
) -> Tuple[int, int]:
    """Rearrange ``items[lo:hi]`` around a pivot, three-way style.

    Returns ``(lt, gt)`` such that ``items[lo:lt]`` are all smaller
    than the pivot, ``items[lt:gt]`` are all equal to it, and
    ``items[gt:hi]`` are all larger. The pivot is the median of the
    first, middle and last keys in the range.
    """
    key_fn = key or (lambda x: x)
    pivot = _median_of_three(
        key_fn(items[lo]), key_fn(items[(lo + hi) // 2]), key_fn(items[hi - 1])
    )
    lt, i, gt = lo, lo, hi
    while i < gt:
        k = key_fn(items[i])
        if k < pivot:
            items[lt], items[i] = items[i], items[lt]
            lt += 1
            i += 1
        elif k > pivot:
            gt -= 1
            items[i], items[gt] = items[gt], items[i]
        else:
            i += 1
    return lt, gt


def quick_sort_inplace(
    items: List[T],
    key: Optional[Callable[[T], object]] = None,
) -> None:
    """Sort ``items`` in place using quick sort.

    Same ordering as :func:`quick_sort`, but the list itself is
    rearranged and nothing is returned. Not stable. Average
    O(n log n) time, O(log n) stack space.
    """
    # Explicit stack of [lo, hi) ranges still to sort. The smaller
    # side is pushed and the loop continues on the larger one, so
    # the stack never holds more than O(log n) ranges.
    stack = [(0, len(items))]
    while stack:
        lo, hi = stack.pop()
        while hi - lo > 1:
            lt, gt = partition3(items, lo, hi, key)
            # Left side [lo, lt), right side [gt, hi); the equal
            # band [lt, gt) is already in its final place.
            if lt - lo < hi - gt:
                stack.append((lo, lt))
                lo = gt
            else:
                stack.append((gt, hi))
                hi = lt


def quick_sort(
    items: Sequence[T],
    key: Optional[Callable[[T], object]] = None,
) -> List[T]:
    """Return a new list with the items of ``items`` in sorted order.

    The input is not modified. Sorting is not stable: equal items
    may change their relative order (use merge sort when that
    matters). Average O(n log n) time. ``key`` works like the
    ``key`` of ``sorted()``.
    """
    result = list(items)
    quick_sort_inplace(result, key)
    return result
