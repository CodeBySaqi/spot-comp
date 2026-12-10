"""Merge sort: stable O(n log n) sorting by divide and conquer.

Classic ARIN-1108 sorting problem: arrange a list in order without
the O(n^2) worst case of insertion or selection sort. Merge sort
splits the list in half again and again until each piece holds a
single element (trivially sorted), then merges neighbouring pieces
back together in order. Merging two sorted lists is a single linear
scan: repeatedly take the smaller of the two front elements, so the
total work is n comparisons per level times log n levels.

The merge takes the left element first on a tie (``<=``), which is
what makes the sort stable: equal items keep their original relative
order. That matters when sorting records by one field while an
earlier ordering by another field must survive.

Two entry points share the same merge logic:

- ``merge_sort`` returns a new sorted list and leaves the input
  untouched, in the style of ``sorted()``.
- ``merge_sort_inplace`` sorts the list it is given, reusing a single
  auxiliary buffer of length n instead of allocating a fresh list at
  every merge.
"""

from typing import Callable, List, Optional, Sequence, TypeVar

T = TypeVar("T")


def merge(
    left: Sequence[T],
    right: Sequence[T],
    key: Optional[Callable[[T], object]] = None,
) -> List[T]:
    """Merge two sorted sequences into one sorted list.

    Both inputs must already be sorted by the same key. Equal keys
    take the left element first, so the merge (and the sort built on
    it) is stable.
    """
    key_fn = key or (lambda x: x)
    out: List[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key_fn(left[i]) <= key_fn(right[j]):
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def merge_sort(
    items: Sequence[T],
    key: Optional[Callable[[T], object]] = None,
) -> List[T]:
    """Return a new list with the items of ``items`` in sorted order.

    The input is not modified. Sorting is stable: equal items keep
    their original relative order. Runs in O(n log n) time and O(n)
    extra space. ``key`` works like the ``key`` of ``sorted()``.
    """
    items = list(items)
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    return merge(
        merge_sort(items[:mid], key),
        merge_sort(items[mid:], key),
        key,
    )


def merge_sort_inplace(
    items: List[T],
    key: Optional[Callable[[T], object]] = None,
) -> None:
    """Sort ``items`` in place using merge sort.

    Same ordering and stability guarantees as :func:`merge_sort`, but
    the list itself is rearranged and nothing is returned. One
    auxiliary buffer of length n is allocated up front and reused for
    every merge, so no new list is built per level.
    """
    key_fn = key or (lambda x: x)
    n = len(items)
    aux = list(items)

    def sort(lo: int, hi: int) -> None:
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        sort(lo, mid)
        sort(mid, hi)
        # Merge items[lo:mid] and items[mid:hi] into aux, copy back.
        i, j, k = lo, mid, lo
        while i < mid and j < hi:
            if key_fn(items[i]) <= key_fn(items[j]):
                aux[k] = items[i]
                i += 1
            else:
                aux[k] = items[j]
                j += 1
            k += 1
        while i < mid:
            aux[k] = items[i]
            i += 1
            k += 1
        while j < hi:
            aux[k] = items[j]
            j += 1
            k += 1
        items[lo:hi] = aux[lo:hi]

    sort(0, n)
