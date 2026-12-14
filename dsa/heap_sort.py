"""Heap sort: O(n log n) sorting with a binary max-heap.

Classic ARIN-1108 sorting problem: arrange a list in order with a
guaranteed O(n log n) worst case and no extra array. Heap sort first
rearranges the list into a max-heap -- every parent is at least as
large as its children, so the largest element sits at index 0 --
then repeatedly swaps that maximum into its final slot at the end
and sifts the new root back down until the heap property holds
again. Each extraction costs O(log n) for the sift, so n extractions
give O(n log n) overall, on already-sorted input just as much as on
random input: there is no bad case the way quick sort has one.

Building the heap bottom-up (sifting down from the last parent to
the root) is O(n), not O(n log n), because most nodes sit near the
leaves where sifting is cheap.

Two entry points:

- ``heap_sort`` returns a new sorted list and leaves the input
  untouched, in the style of ``sorted()``. It accepts a ``key``
  function; equal keys keep their original order because each item
  carries its original index as a tie-breaker.
- ``heap_sort_inplace`` sorts the list it is given using O(1) extra
  space. Without the index tie-breaker it is not stable: equal
  elements may come out in a different order than they went in.
"""

from typing import Callable, List, Optional, Sequence, TypeVar

T = TypeVar("T")


def _sift_down(items: list, start: int, end: int, key_fn) -> None:
    """Restore the max-heap property below ``start``.

    Only indices in ``[0, end)`` belong to the heap; everything from
    ``end`` on is already in its final sorted place. The children of
    index ``i`` live at ``2*i + 1`` and ``2*i + 2``.
    """
    root = start
    while True:
        child = 2 * root + 1
        if child >= end:
            return
        # Pick the larger child so the bigger one rises.
        if child + 1 < end and key_fn(items[child]) < key_fn(items[child + 1]):
            child += 1
        if key_fn(items[root]) < key_fn(items[child]):
            items[root], items[child] = items[child], items[root]
            root = child
        else:
            return


def build_max_heap(items: Sequence[T], key=None) -> List[T]:
    """Return a new list holding the same items as a max-heap.

    The result satisfies ``heap[i] >= heap[2*i + 1]`` and
    ``heap[i] >= heap[2*i + 2]`` (by ``key``) wherever those children
    exist, so ``heap[0]`` is a maximum element. The input is not
    modified. Runs in O(n) time.
    """
    key_fn = key or (lambda x: x)
    heap = list(items)
    # Parents occupy indices [0, n // 2); sift each one down,
    # deepest first, so every subtree is a heap before its parent
    # is fixed.
    for start in range(len(heap) // 2 - 1, -1, -1):
        _sift_down(heap, start, len(heap), key_fn)
    return heap


def heap_sort_inplace(items: List[T]) -> None:
    """Sort ``items`` in place using heap sort.

    Guaranteed O(n log n) time and O(1) extra space, but not
    stable. Nothing is returned.
    """
    n = len(items)
    identity = lambda x: x  # noqa: E731 - plain comparisons, no key
    for start in range(n // 2 - 1, -1, -1):
        _sift_down(items, start, n, identity)
    # Move the maximum (index 0) to the end of the shrinking heap,
    # then sift the replacement root back down.
    for end in range(n - 1, 0, -1):
        items[0], items[end] = items[end], items[0]
        _sift_down(items, 0, end, identity)


def heap_sort(
    items: Sequence[T],
    key: Optional[Callable[[T], object]] = None,
) -> List[T]:
    """Return a new list with the items of ``items`` in sorted order.

    The input is not modified. Runs in O(n log n) time. ``key``
    works like the ``key`` of ``sorted()``, and sorting is stable:
    equal keys keep their original relative order, because each
    item is decorated with its original index as a tie-breaker
    before the heap is built.
    """
    key_fn = key or (lambda x: x)
    decorated = [(key_fn(item), index, item) for index, item in enumerate(items)]
    # Compare on (key, index) only; the item itself is never
    # compared, so unorderable records sort fine by key.
    _sort_decorated(decorated)
    return [item for _, _, item in decorated]


def _sort_decorated(decorated: list) -> list:
    """Heap-sort ``(key, index, item)`` triples in place by key/index."""
    n = len(decorated)
    pair = lambda entry: (entry[0], entry[1])  # noqa: E731
    for start in range(n // 2 - 1, -1, -1):
        _sift_down(decorated, start, n, pair)
    for end in range(n - 1, 0, -1):
        decorated[0], decorated[end] = decorated[end], decorated[0]
        _sift_down(decorated, 0, end, pair)
    return decorated
