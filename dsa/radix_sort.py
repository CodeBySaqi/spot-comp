"""Counting sort and radix sort: sorting without comparing elements.

Classic ARIN-1108 sorting problem: beat the O(n log n) comparison
lower bound by not comparing at all. When the keys are integers from
a known range, counting sort tallies how many times each value
occurs, turns the tallies into starting positions with a prefix sum,
and places every element directly into its final slot -- O(n + k)
for a value range of size k. Walking the input backwards while
placing keeps equal keys in their original order, so the sort is
stable, which is exactly what radix sort needs.

Radix sort extends the idea to wide integers: sort by the least
significant digit first, then the next, and so on, using a stable
counting sort for each digit (least-significant-digit first). Because
each pass is stable, the ordering built by the lower digits survives
the higher ones, so after the most significant digit the list is
fully sorted. With d digits the cost is O(d * (n + base)) -- linear
when the number of digits is treated as fixed. Negative numbers are
handled by offsetting every value by the minimum, which shifts the
whole range to start at zero without changing the order.

Two entry points, both returning a new list and leaving the input
untouched, in the style of ``sorted()``:

- ``counting_sort`` for integer keys in a modest range; it accepts a
  ``key`` function returning ints, and raises ``ValueError`` if the
  range is absurdly larger than the input (counting sort would waste
  memory there -- use radix sort instead).
- ``radix_sort`` for plain integers of any magnitude, positive or
  negative.
"""

from typing import Callable, List, Optional, Sequence, TypeVar

T = TypeVar("T")

# Refuse counting-sort ranges more than this many times the input
# size (plus slack): the tally array would dwarf the data.
_MAX_RANGE_FACTOR = 100
_MAX_RANGE_SLACK = 1024


def counting_sort(
    items: Sequence[T], key: Optional[Callable[[T], int]] = None
) -> List[T]:
    """Return ``items`` sorted by integer key, stably, in O(n + k).

    ``key`` defaults to the item itself, so plain ints sort directly.
    Negative keys are fine: the tally array is offset by the minimum
    key. Raises ``ValueError`` when the key range is far larger than
    the input, where the tally array would be mostly empty.
    """
    key_fn = key if key is not None else (lambda x: x)
    pairs = [(key_fn(item), item) for item in items]
    if not pairs:
        return []
    lo = min(k for k, _ in pairs)
    hi = max(k for k, _ in pairs)
    span = hi - lo + 1
    if span > _MAX_RANGE_FACTOR * len(pairs) + _MAX_RANGE_SLACK:
        raise ValueError(
            f"key range {span} is too large for {len(pairs)} items; "
            "use radix_sort instead"
        )
    # Tally, then prefix-sum into end positions for each key.
    counts = [0] * span
    for k, _ in pairs:
        counts[k - lo] += 1
    for i in range(1, span):
        counts[i] += counts[i - 1]
    out: List[T] = [None] * len(pairs)  # type: ignore[list-item]
    # Place backwards so equal keys keep their original order.
    for k, item in reversed(pairs):
        counts[k - lo] -= 1
        out[counts[k - lo]] = item
    return out


def _counting_pass(values: List[int], place: int, base: int) -> List[int]:
    """One stable counting-sort pass on the digit at ``place``."""
    counts = [0] * base
    for v in values:
        counts[(v // place) % base] += 1
    for i in range(1, base):
        counts[i] += counts[i - 1]
    out = [0] * len(values)
    for v in reversed(values):
        digit = (v // place) % base
        counts[digit] -= 1
        out[counts[digit]] = v
    return out


def radix_sort(values: Sequence[int], base: int = 10) -> List[int]:
    """Return ``values`` sorted ascending, LSD radix sort.

    Works for integers of any magnitude, negative included: every
    value is offset by the minimum so all digits are non-negative,
    the digit passes run least-significant first, and the offset is
    removed at the end. ``base`` is the digit radix (10 for decimal
    digits); larger bases mean fewer passes but bigger tally arrays.
    """
    if base < 2:
        raise ValueError("base must be at least 2")
    nums = list(values)
    if len(nums) < 2:
        return nums
    lo = min(nums)
    shifted = [v - lo for v in nums]
    place = 1
    largest = max(shifted)
    while largest // place > 0:
        shifted = _counting_pass(shifted, place, base)
        place *= base
    return [v + lo for v in shifted]
