"""Tests for merge sort (dsa/merge_sort.py)."""

import random

from dsa.merge_sort import merge, merge_sort, merge_sort_inplace


def test_empty_and_single():
    assert merge_sort([]) == []
    assert merge_sort([7]) == [7]
    items = [7]
    merge_sort_inplace(items)
    assert items == [7]


def test_already_sorted():
    assert merge_sort([1, 2, 3, 4, 5]) == [1, 2, 3, 4, 5]


def test_reverse_sorted():
    assert merge_sort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]


def test_duplicates():
    assert merge_sort([3, 1, 2, 1, 3, 2]) == [1, 1, 2, 2, 3, 3]


def test_negatives_and_floats():
    assert merge_sort([0, -3, 2.5, -1, 2.5, 10]) == [-3, -1, 0, 2.5, 2.5, 10]


def test_strings():
    assert merge_sort(["pear", "apple", "fig", "banana"]) == [
        "apple",
        "banana",
        "fig",
        "pear",
    ]


def test_does_not_mutate_input():
    original = [5, 2, 8, 1]
    assert merge_sort(original) == [1, 2, 5, 8]
    assert original == [5, 2, 8, 1]


def test_returns_new_list():
    original = [3, 1, 2]
    result = merge_sort(original)
    assert result is not original


def test_stability():
    # Equal keys keep their original order: (key, tag) pairs sorted
    # by key must come out with tags in their original sequence.
    items = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e")]
    assert merge_sort(items, key=lambda p: p[0]) == [
        (1, "b"),
        (1, "d"),
        (2, "a"),
        (2, "c"),
        (2, "e"),
    ]


def test_key_function():
    words = ["banana", "fig", "apple", "kiwi"]
    assert merge_sort(words, key=len) == ["fig", "kiwi", "apple", "banana"]
    records = [{"age": 30}, {"age": 20}, {"age": 25}]
    assert merge_sort(records, key=lambda r: r["age"]) == [
        {"age": 20},
        {"age": 25},
        {"age": 30},
    ]


def test_merge_helper_hand_checked():
    assert merge([1, 3, 5], [2, 4, 6]) == [1, 2, 3, 4, 5, 6]
    assert merge([], [1, 2]) == [1, 2]
    assert merge([1, 2], []) == [1, 2]
    assert merge([], []) == []
    # Equal elements take the left one first (stability).
    assert merge([2, 2], [2]) == [2, 2, 2]
    # With a key, both inputs must already be sorted by that key.
    assert merge([4, 1], [3, 2], key=lambda x: -x) == [4, 3, 2, 1]


def test_inplace_sorts_and_returns_none():
    items = [9, 4, 7, 1, 5]
    assert merge_sort_inplace(items) is None
    assert items == [1, 4, 5, 7, 9]


def test_inplace_empty_and_sorted():
    items: list = []
    merge_sort_inplace(items)
    assert items == []
    items = [1, 2, 3]
    merge_sort_inplace(items)
    assert items == [1, 2, 3]


def test_matches_sorted_on_random_lists():
    rng = random.Random(20261210)
    for _ in range(100):
        size = rng.randint(0, 40)
        items = [rng.randint(-50, 50) for _ in range(size)]
        assert merge_sort(items) == sorted(items)
    for _ in range(20):
        size = rng.randint(0, 30)
        items = [rng.choice("abcd") for _ in range(size)]
        assert merge_sort(items) == sorted(items)


def test_inplace_matches_sorted_on_random_lists():
    rng = random.Random(20261210)
    for _ in range(60):
        size = rng.randint(0, 40)
        items = [rng.randint(-100, 100) for _ in range(size)]
        expected = sorted(items)
        merge_sort_inplace(items)
        assert items == expected


def test_inplace_stability_on_random_lists():
    # In-place variant must be stable too: equal keys keep order.
    rng = random.Random(20261210)
    for _ in range(30):
        items = [(rng.randint(0, 3), i) for i in range(rng.randint(0, 25))]
        expected = sorted(items, key=lambda p: p[0])
        merge_sort_inplace(items, key=lambda p: p[0])
        assert items == expected


def test_large_inputs_stay_fast():
    rng = random.Random(20261210)
    items = [rng.randint(-1_000_000, 1_000_000) for _ in range(10_000)]
    assert merge_sort(items) == sorted(items)
    merge_sort_inplace(items)
    assert items == sorted(items)
    # Worst case for naive sorts (already sorted) stays linearithmic.
    assert merge_sort(list(range(10_000))) == list(range(10_000))
