"""Tests for heap sort (dsa/heap_sort.py)."""

import random

from dsa.heap_sort import build_max_heap, heap_sort, heap_sort_inplace


def _is_max_heap(heap, key=lambda x: x):
    return all(
        key(heap[i]) >= key(heap[child])
        for i in range(len(heap))
        for child in (2 * i + 1, 2 * i + 2)
        if child < len(heap)
    )


def test_empty_and_single():
    assert heap_sort([]) == []
    assert heap_sort([7]) == [7]
    items = [7]
    heap_sort_inplace(items)
    assert items == [7]
    assert build_max_heap([]) == []


def test_already_sorted():
    assert heap_sort([1, 2, 3, 4, 5]) == [1, 2, 3, 4, 5]


def test_reverse_sorted():
    assert heap_sort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]


def test_duplicates():
    assert heap_sort([3, 1, 2, 1, 3, 2]) == [1, 1, 2, 2, 3, 3]
    assert heap_sort([4, 4, 4, 4]) == [4, 4, 4, 4]


def test_negatives_and_floats():
    assert heap_sort([0, -3, 2.5, -1, 2.5, 10]) == [-3, -1, 0, 2.5, 2.5, 10]


def test_strings():
    assert heap_sort(["pear", "apple", "fig", "banana"]) == [
        "apple",
        "banana",
        "fig",
        "pear",
    ]


def test_does_not_mutate_input():
    original = [5, 2, 8, 1]
    assert heap_sort(original) == [1, 2, 5, 8]
    assert original == [5, 2, 8, 1]
    heap = build_max_heap(original)
    assert sorted(heap) == [1, 2, 5, 8]
    assert original == [5, 2, 8, 1]


def test_build_max_heap_hand_checked():
    heap = build_max_heap([3, 1, 4, 1, 5, 9, 2, 6])
    assert heap[0] == 9  # maximum at the root
    assert _is_max_heap(heap)
    assert sorted(heap) == [1, 1, 2, 3, 4, 5, 6, 9]
    # Already a heap stays a heap; single element trivially is one.
    assert _is_max_heap(build_max_heap([9, 5, 6, 1, 2]))
    assert build_max_heap([42]) == [42]


def test_build_max_heap_with_key():
    words = ["banana", "fig", "apple", "kiwi"]
    heap = build_max_heap(words, key=len)
    assert len(heap[0]) == 6  # longest word at the root
    assert _is_max_heap(heap, key=len)


def test_stability_with_key():
    # Equal keys keep their original order thanks to the index
    # tie-breaker, even though plain heap sort is not stable.
    items = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e")]
    assert heap_sort(items, key=lambda p: p[0]) == [
        (1, "b"),
        (1, "d"),
        (2, "a"),
        (2, "c"),
        (2, "e"),
    ]


def test_key_function():
    words = ["banana", "fig", "apple", "kiwi"]
    assert heap_sort(words, key=len) == ["fig", "kiwi", "apple", "banana"]
    # Records that cannot be compared directly sort fine by key.
    records = [{"age": 30}, {"age": 20}, {"age": 25}]
    assert heap_sort(records, key=lambda r: r["age"]) == [
        {"age": 20},
        {"age": 25},
        {"age": 30},
    ]


def test_inplace_sorts_and_returns_none():
    items = [9, 4, 7, 1, 5]
    assert heap_sort_inplace(items) is None
    assert items == [1, 4, 5, 7, 9]


def test_inplace_empty_and_sorted():
    items: list = []
    heap_sort_inplace(items)
    assert items == []
    items = [1, 2, 3]
    heap_sort_inplace(items)
    assert items == [1, 2, 3]
    items = [3, 2, 1]
    heap_sort_inplace(items)
    assert items == [1, 2, 3]


def test_matches_sorted_on_random_lists():
    rng = random.Random(20261212)
    for _ in range(100):
        size = rng.randint(0, 40)
        items = [rng.randint(-50, 50) for _ in range(size)]
        assert heap_sort(items) == sorted(items)
    for _ in range(20):
        size = rng.randint(0, 30)
        items = [rng.choice("abcd") for _ in range(size)]
        assert heap_sort(items) == sorted(items)


def test_inplace_and_heap_property_on_random_lists():
    rng = random.Random(20261212)
    for _ in range(60):
        size = rng.randint(0, 40)
        items = [rng.randint(-100, 100) for _ in range(size)]
        heap = build_max_heap(items)
        assert _is_max_heap(heap)
        assert sorted(heap) == sorted(items)
        expected = sorted(items)
        heap_sort_inplace(items)
        assert items == expected


def test_stability_on_random_lists():
    rng = random.Random(20261212)
    for _ in range(30):
        items = [(rng.randint(0, 3), i) for i in range(rng.randint(0, 25))]
        expected = sorted(items, key=lambda p: p[0])
        assert heap_sort(items, key=lambda p: p[0]) == expected


def test_large_inputs_stay_fast():
    rng = random.Random(20261212)
    items = [rng.randint(-1_000_000, 1_000_000) for _ in range(10_000)]
    assert heap_sort(items) == sorted(items)
    heap_sort_inplace(items)
    assert items == sorted(items)
    # No bad case: sorted and reverse-sorted stay O(n log n) too.
    assert heap_sort(list(range(10_000))) == list(range(10_000))
    assert heap_sort(list(range(10_000, 0, -1))) == list(range(1, 10_001))
