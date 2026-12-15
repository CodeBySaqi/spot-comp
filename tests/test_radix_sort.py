"""Tests for counting sort and radix sort (dsa/radix_sort.py)."""

import random
import time

import pytest

from dsa.radix_sort import counting_sort, radix_sort


# --- counting_sort ---------------------------------------------------

def test_counting_empty():
    assert counting_sort([]) == []


def test_counting_single():
    assert counting_sort([7]) == [7]


def test_counting_basic():
    assert counting_sort([4, 2, 2, 8, 3, 3, 1]) == [1, 2, 2, 3, 3, 4, 8]


def test_counting_negatives():
    assert counting_sort([0, -3, 5, -3, 2, -10]) == [-10, -3, -3, 0, 2, 5]


def test_counting_all_equal():
    assert counting_sort([9] * 50) == [9] * 50


def test_counting_does_not_mutate_input():
    data = [3, 1, 2]
    counting_sort(data)
    assert data == [3, 1, 2]


def test_counting_is_stable_with_key():
    records = [("a", 2), ("b", 1), ("c", 2), ("d", 1), ("e", 2)]
    assert counting_sort(records, key=lambda r: r[1]) == [
        ("b", 1), ("d", 1), ("a", 2), ("c", 2), ("e", 2),
    ]


def test_counting_huge_range_raises():
    with pytest.raises(ValueError):
        counting_sort([0, 10**9])


def test_counting_cross_check_random():
    rng = random.Random(42)
    for _ in range(210):
        data = [rng.randint(-50, 50) for _ in range(rng.randint(0, 80))]
        assert counting_sort(data) == sorted(data)


# --- radix_sort ------------------------------------------------------

def test_radix_empty_and_single():
    assert radix_sort([]) == []
    assert radix_sort([-5]) == [-5]


def test_radix_basic():
    assert radix_sort([170, 45, 75, 90, 802, 24, 2, 66]) == [
        2, 24, 45, 66, 75, 90, 170, 802,
    ]


def test_radix_negatives():
    assert radix_sort([3, -1, 0, -100, 55, -2]) == [-100, -2, -1, 0, 3, 55]


def test_radix_large_magnitudes():
    data = [10**18, -(10**18), 123456789012345678, 1, -1, 0]
    assert radix_sort(data) == sorted(data)


def test_radix_already_sorted_and_reversed():
    assert radix_sort([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert radix_sort([4, 3, 2, 1]) == [1, 2, 3, 4]


def test_radix_does_not_mutate_input():
    data = [30, 10, 20]
    radix_sort(data)
    assert data == [30, 10, 20]


def test_radix_other_bases():
    data = [255, 16, 0, 4096, 7, 1024, -3]
    for base in (2, 8, 16, 256, 1000):
        assert radix_sort(data, base=base) == sorted(data)


def test_radix_bad_base_raises():
    with pytest.raises(ValueError):
        radix_sort([1, 2], base=1)


def test_radix_cross_check_random():
    rng = random.Random(1234)
    for _ in range(210):
        data = [
            rng.randint(-(10**9), 10**9) for _ in range(rng.randint(0, 80))
        ]
        assert radix_sort(data) == sorted(data)


def test_radix_many_duplicates():
    rng = random.Random(7)
    data = [rng.choice([1, 2, 3]) for _ in range(5000)]
    assert radix_sort(data) == sorted(data)


def test_radix_large_input_is_fast():
    rng = random.Random(99)
    data = [rng.randint(0, 10**9) for _ in range(100_000)]
    start = time.perf_counter()
    result = radix_sort(data)
    elapsed = time.perf_counter() - start
    assert result == sorted(data)
    assert elapsed < 2.0
