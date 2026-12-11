"""Tests for quick sort (dsa/quick_sort.py)."""

import random

from dsa.quick_sort import partition3, quick_sort, quick_sort_inplace


def test_empty_and_single():
    assert quick_sort([]) == []
    assert quick_sort([7]) == [7]
    items = [7]
    quick_sort_inplace(items)
    assert items == [7]


def test_already_sorted():
    assert quick_sort([1, 2, 3, 4, 5]) == [1, 2, 3, 4, 5]


def test_reverse_sorted():
    assert quick_sort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]


def test_duplicates():
    assert quick_sort([3, 1, 2, 1, 3, 2]) == [1, 1, 2, 2, 3, 3]
    # All equal: the three-way partition finishes in one pass.
    assert quick_sort([4] * 100) == [4] * 100


def test_negatives_and_floats():
    assert quick_sort([0, -3, 2.5, -1, 2.5, 10]) == [-3, -1, 0, 2.5, 2.5, 10]


def test_strings():
    assert quick_sort(["pear", "apple", "fig", "banana"]) == [
        "apple",
        "banana",
        "fig",
        "pear",
    ]


def test_does_not_mutate_input():
    original = [5, 2, 8, 1]
    assert quick_sort(original) == [1, 2, 5, 8]
    assert original == [5, 2, 8, 1]


def test_returns_new_list():
    original = [3, 1, 2]
    result = quick_sort(original)
    assert result is not original


def test_key_function():
    words = ["banana", "fig", "apple", "kiwi"]
    assert sorted(quick_sort(words, key=len), key=len) == sorted(words, key=len)
    assert [len(w) for w in quick_sort(words, key=len)] == [3, 4, 5, 6]
    records = [{"age": 30}, {"age": 20}, {"age": 25}]
    assert quick_sort(records, key=lambda r: r["age"]) == [
        {"age": 20},
        {"age": 25},
        {"age": 30},
    ]


def test_partition3_bands():
    # Median of first/middle/last of [5, 1, 4, 4, 2, 3] is 4, so the
    # bands must be <4, ==4, >4 and together a permutation of the input.
    items = [5, 1, 4, 4, 2, 3]
    lt, gt = partition3(items, 0, len(items))
    assert all(x < 4 for x in items[:lt])
    assert items[lt:gt] == [4, 4]
    assert all(x > 4 for x in items[gt:])
    assert sorted(items) == [1, 2, 3, 4, 4, 5]


def test_partition3_subrange_only():
    items = [99, 5, 1, 4, 2, 88]
    lt, gt = partition3(items, 1, 5)
    assert items[0] == 99 and items[5] == 88
    assert sorted(items[1:5]) == [1, 2, 4, 5]
    assert 1 <= lt <= gt <= 5


def test_inplace_sorts_and_returns_none():
    items = [9, 4, 7, 1, 5]
    assert quick_sort_inplace(items) is None
    assert items == [1, 4, 5, 7, 9]


def test_inplace_empty_and_sorted():
    items: list = []
    quick_sort_inplace(items)
    assert items == []
    items = [1, 2, 3]
    quick_sort_inplace(items)
    assert items == [1, 2, 3]


def test_matches_sorted_on_random_lists():
    rng = random.Random(20261211)
    for _ in range(100):
        size = rng.randint(0, 40)
        items = [rng.randint(-50, 50) for _ in range(size)]
        assert quick_sort(items) == sorted(items)
    for _ in range(20):
        size = rng.randint(0, 30)
        items = [rng.choice("abcd") for _ in range(size)]
        assert quick_sort(items) == sorted(items)


def test_inplace_matches_sorted_on_random_lists():
    rng = random.Random(20261211)
    for _ in range(60):
        size = rng.randint(0, 40)
        items = [rng.randint(-100, 100) for _ in range(size)]
        expected = sorted(items)
        quick_sort_inplace(items)
        assert items == expected


def test_many_duplicates_stay_fast():
    # Only 3 distinct values in 10k items: without the three-way
    # partition this degenerates; with it, it is a few linear passes.
    rng = random.Random(20261211)
    items = [rng.choice([1, 2, 3]) for _ in range(10_000)]
    assert quick_sort(items) == sorted(items)


def test_large_inputs_stay_fast():
    rng = random.Random(20261211)
    items = [rng.randint(-1_000_000, 1_000_000) for _ in range(10_000)]
    assert quick_sort(items) == sorted(items)
    quick_sort_inplace(items)
    assert items == sorted(items)
    # Sorted / reverse-sorted input (the classic quick sort trap)
    # stays linearithmic thanks to the median-of-three pivot.
    assert quick_sort(list(range(10_000))) == list(range(10_000))
    assert quick_sort(list(range(10_000, 0, -1))) == list(range(1, 10_001))
