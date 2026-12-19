"""Tests for dsa.fenwick_tree."""

import random

import pytest

from dsa.fenwick_tree import FenwickTree


def test_empty_tree():
    tree = FenwickTree([])
    assert len(tree) == 0
    assert tree.total() == 0
    assert tree.prefix_sum(0) == 0
    assert tree.range_sum(0, 0) == 0
    assert tree.to_list() == []


def test_single_element():
    tree = FenwickTree([7])
    assert tree.prefix_sum(0) == 0
    assert tree.prefix_sum(1) == 7
    assert tree.point_query(0) == 7
    tree.add(0, -2)
    assert tree.total() == 5


def test_prefix_and_range_sums_hand_checked():
    tree = FenwickTree([5, 2, 8, 1, 9])
    assert [tree.prefix_sum(i) for i in range(6)] == [0, 5, 7, 15, 16, 25]
    assert tree.range_sum(1, 4) == 11
    assert tree.range_sum(0, 5) == 25
    assert tree.range_sum(2, 2) == 0


def test_add_and_set():
    tree = FenwickTree([1, 2, 3, 4])
    tree.add(2, 10)
    assert tree.to_list() == [1, 2, 13, 4]
    tree.set(0, 100)
    assert tree.to_list() == [100, 2, 13, 4]
    assert tree.total() == 119
    tree.set(0, 100)  # assigning the same value is a no-op
    assert tree.total() == 119


def test_negative_values():
    tree = FenwickTree([3, -1, 4, -2])
    assert tree.range_sum(0, 4) == 4
    assert tree.range_sum(1, 3) == 3
    tree.add(3, -8)
    assert tree.total() == -4


def test_float_values():
    tree = FenwickTree([0.5, 1.25, 2.75])
    assert tree.total() == pytest.approx(4.5)
    tree.add(1, 0.75)
    assert tree.point_query(1) == pytest.approx(2.0)


def test_out_of_range_raises():
    tree = FenwickTree([1, 2, 3])
    with pytest.raises(IndexError):
        tree.add(3, 1)
    with pytest.raises(IndexError):
        tree.add(-1, 1)
    with pytest.raises(IndexError):
        tree.prefix_sum(4)
    with pytest.raises(IndexError):
        tree.range_sum(2, 1)
    with pytest.raises(IndexError):
        tree.point_query(3)


def test_find_kth_hand_checked():
    tree = FenwickTree([5, 2, 8, 1, 9])  # prefixes: 5, 7, 15, 16, 25
    assert tree.find_kth(1) == 0
    assert tree.find_kth(5) == 0
    assert tree.find_kth(6) == 1
    assert tree.find_kth(15) == 2
    assert tree.find_kth(16) == 3
    assert tree.find_kth(25) == 4


def test_find_kth_skips_zeros():
    tree = FenwickTree([0, 0, 3, 0, 2])
    assert tree.find_kth(1) == 2
    assert tree.find_kth(3) == 2
    assert tree.find_kth(4) == 4
    assert tree.find_kth(5) == 4


def test_find_kth_out_of_range_raises():
    tree = FenwickTree([1, 2, 3])
    with pytest.raises(ValueError):
        tree.find_kth(0)
    with pytest.raises(ValueError):
        tree.find_kth(7)
    with pytest.raises(ValueError):
        FenwickTree([]).find_kth(1)


def test_find_kth_after_updates():
    tree = FenwickTree([1, 1, 1, 1])
    tree.add(0, 10)
    assert tree.find_kth(11) == 0
    assert tree.find_kth(12) == 1
    tree.set(0, 0)
    assert tree.find_kth(1) == 1
    assert tree.find_kth(3) == 3


def test_repr_and_len():
    tree = FenwickTree([4, 5])
    assert len(tree) == 2
    assert repr(tree) == "FenwickTree([4, 5])"


def test_random_operations_match_brute_force():
    rng = random.Random(20261218)
    for _ in range(60):
        n = rng.randint(0, 40)
        values = [rng.randint(-20, 20) for _ in range(n)]
        tree = FenwickTree(values)
        for _ in range(60):
            if n and rng.random() < 0.4:
                i = rng.randrange(n)
                if rng.random() < 0.5:
                    delta = rng.randint(-10, 10)
                    tree.add(i, delta)
                    values[i] += delta
                else:
                    values[i] = rng.randint(-20, 20)
                    tree.set(i, values[i])
            lo = rng.randint(0, n)
            hi = rng.randint(lo, n)
            assert tree.range_sum(lo, hi) == sum(values[lo:hi])
            assert tree.prefix_sum(hi) == sum(values[:hi])
            assert tree.total() == sum(values)
        assert tree.to_list() == values


def test_random_find_kth_matches_brute_force():
    rng = random.Random(42)
    for _ in range(60):
        n = rng.randint(1, 50)
        values = [rng.randint(0, 5) for _ in range(n)]
        if sum(values) == 0:
            values[0] = 1
        tree = FenwickTree(values)
        for k in range(1, sum(values) + 1):
            running = 0
            expected = next(
                i for i, v in enumerate(values) if (running := running + v) >= k
            )
            assert tree.find_kth(k) == expected


def test_power_of_two_and_odd_sizes():
    for n in (1, 2, 3, 7, 8, 9, 15, 16, 17, 31, 32, 33):
        values = list(range(1, n + 1))
        tree = FenwickTree(values)
        assert tree.total() == n * (n + 1) // 2
        assert tree.find_kth(tree.total()) == n - 1
        assert tree.find_kth(1) == 0


def test_large_input():
    n = 100_000
    tree = FenwickTree([1] * n)
    assert tree.total() == n
    assert tree.range_sum(10_000, 20_000) == 10_000
    assert tree.find_kth(50_000) == 49_999
    tree.add(0, n)
    assert tree.find_kth(n + 1) == 0
    assert tree.find_kth(n + 2) == 1
