"""Tests for dsa/segment_tree.py.

The brute-force cross-checks keep a plain list alongside the tree,
apply the same random operations to both, and compare every query
against the obvious O(n) scan of the list.
"""

import random
import time

import pytest

from dsa.segment_tree import SegmentTree


def test_empty_tree():
    tree = SegmentTree([])
    assert len(tree) == 0
    assert tree.to_list() == []
    assert tree.range_sum(0, 0) == 0


def test_single_element():
    tree = SegmentTree([42])
    assert tree.range_sum(0, 1) == 42
    assert tree.range_min(0, 1) == 42
    assert tree.range_max(0, 1) == 42
    assert tree.point_query(0) == 42


def test_whole_range_aggregates():
    tree = SegmentTree([5, 2, 8, 1, 9, 3])
    assert tree.range_sum(0, 6) == 28
    assert tree.range_min(0, 6) == 1
    assert tree.range_max(0, 6) == 9


def test_partial_ranges_are_half_open():
    tree = SegmentTree([5, 2, 8, 1, 9, 3])
    assert tree.range_sum(1, 4) == 2 + 8 + 1  # index 4 excluded
    assert tree.range_min(2, 5) == 1
    assert tree.range_max(0, 2) == 5  # the 8 at index 2 is excluded


def test_empty_range_sum_is_zero():
    tree = SegmentTree([1, 2, 3])
    assert tree.range_sum(2, 2) == 0


def test_empty_range_min_max_raise():
    tree = SegmentTree([1, 2, 3])
    with pytest.raises(ValueError):
        tree.range_min(1, 1)
    with pytest.raises(ValueError):
        tree.range_max(1, 1)


def test_out_of_bounds_ranges_raise():
    tree = SegmentTree([1, 2, 3])
    for lo, hi in [(-1, 2), (0, 4), (2, 1), (0, -1)]:
        with pytest.raises(IndexError):
            tree.range_sum(lo, hi)
        with pytest.raises(IndexError):
            tree.range_add(lo, hi, 1)


def test_out_of_bounds_index_raises():
    tree = SegmentTree([1, 2, 3])
    with pytest.raises(IndexError):
        tree.point_query(3)
    with pytest.raises(IndexError):
        tree.point_update(-1, 0)


def test_point_update_changes_aggregates():
    tree = SegmentTree([5, 2, 8, 1, 9])
    tree.point_update(3, 100)
    assert tree.to_list() == [5, 2, 8, 100, 9]
    assert tree.range_max(0, 5) == 100
    assert tree.range_min(0, 5) == 2
    assert tree.range_sum(0, 5) == 124


def test_range_add_whole_array():
    tree = SegmentTree([1, 2, 3, 4])
    tree.range_add(0, 4, 10)
    assert tree.to_list() == [11, 12, 13, 14]
    assert tree.range_sum(0, 4) == 50
    assert tree.range_min(0, 4) == 11


def test_range_add_partial_and_negative():
    tree = SegmentTree([1, 2, 3, 4, 5])
    tree.range_add(1, 4, -2)
    assert tree.to_list() == [1, 0, 1, 2, 5]
    assert tree.range_max(0, 5) == 5
    assert tree.range_min(0, 5) == 0


def test_overlapping_range_adds_stack():
    tree = SegmentTree([0, 0, 0, 0, 0, 0])
    tree.range_add(0, 4, 1)
    tree.range_add(2, 6, 1)
    tree.range_add(2, 4, 1)
    assert tree.to_list() == [1, 1, 3, 3, 1, 1]
    assert tree.range_sum(0, 6) == 10


def test_point_update_after_lazy_range_add():
    # The pending lazy tag must be pushed before the leaf is set,
    # or neighbours would lose their pending addition.
    tree = SegmentTree([1, 1, 1, 1])
    tree.range_add(0, 4, 5)
    tree.point_update(2, 0)
    assert tree.to_list() == [6, 6, 0, 6]
    assert tree.range_sum(0, 4) == 18


def test_range_add_after_point_update():
    tree = SegmentTree([3, 1, 4, 1, 5])
    tree.point_update(0, 10)
    tree.range_add(0, 5, -1)
    assert tree.to_list() == [9, 0, 3, 0, 4]
    assert tree.range_min(0, 5) == 0


def test_negative_values():
    tree = SegmentTree([-5, -1, -9, -2])
    assert tree.range_max(0, 4) == -1
    assert tree.range_min(0, 4) == -9
    assert tree.range_sum(0, 4) == -17


def test_input_list_is_not_mutated():
    values = [4, 2, 7]
    tree = SegmentTree(values)
    tree.range_add(0, 3, 100)
    tree.point_update(0, -1)
    assert values == [4, 2, 7]


def test_repr_shows_current_values():
    tree = SegmentTree([1, 2, 3])
    tree.range_add(0, 2, 5)
    assert repr(tree) == "SegmentTree([6, 7, 3])"


def test_random_operations_match_brute_force():
    rng = random.Random(20261216)
    for _ in range(60):
        n = rng.randint(1, 40)
        mirror = [rng.randint(-50, 50) for _ in range(n)]
        tree = SegmentTree(mirror)
        for _ in range(60):
            lo = rng.randint(0, n - 1)
            hi = rng.randint(lo + 1, n)
            op = rng.random()
            if op < 0.35:
                delta = rng.randint(-20, 20)
                tree.range_add(lo, hi, delta)
                for i in range(lo, hi):
                    mirror[i] += delta
            elif op < 0.55:
                index = rng.randrange(n)
                value = rng.randint(-50, 50)
                tree.point_update(index, value)
                mirror[index] = value
            else:
                assert tree.range_sum(lo, hi) == sum(mirror[lo:hi])
                assert tree.range_min(lo, hi) == min(mirror[lo:hi])
                assert tree.range_max(lo, hi) == max(mirror[lo:hi])
        assert tree.to_list() == mirror


def test_large_input_stays_fast():
    n = 50_000
    tree = SegmentTree(list(range(n)))
    start = time.perf_counter()
    for i in range(2_000):
        tree.range_add(i, n - i, 1)
        tree.range_sum(0, n)
        tree.range_min(0, n)
    elapsed = time.perf_counter() - start
    # O(log n) per op: 6,000 ops on 50k elements is milliseconds;
    # an O(n)-per-op scan would need ~10^8 steps here.
    assert elapsed < 2.0
