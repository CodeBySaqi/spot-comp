"""Tests for dsa/sparse_table.py.

Hand-checked cases first, then cross-checks against brute-force
scans on random arrays (min, max, gcd, argmin), plus edge cases:
empty array, single element, power-of-two lengths, bad ranges.
"""

import random
from math import gcd

import pytest

from dsa.sparse_table import SparseTable, range_gcd, range_minimum


def test_hand_checked_minimum():
    st = SparseTable([7, 2, 3, 0, 5, 10, 3, 12, 18])
    assert st.query(0, 9) == 0
    assert st.query(0, 3) == 2
    assert st.query(4, 9) == 3
    assert st.query(5, 6) == 10
    assert st.query(7, 9) == 12


def test_hand_checked_maximum():
    st = SparseTable([7, 2, 3, 0, 5, 10, 3, 12, 18], op=max)
    assert st.query(0, 9) == 18
    assert st.query(0, 4) == 7
    assert st.query(3, 7) == 10


def test_argmin_first_on_ties():
    st = SparseTable([4, 1, 7, 1, 9, 1])
    assert st.argmin(0, 6) == 1
    assert st.argmin(2, 6) == 3
    assert st.argmin(0, 1) == 0
    assert st.argmin(4, 6) == 5


def test_single_element():
    st = SparseTable([42])
    assert len(st) == 1
    assert st.query(0, 1) == 42
    assert st.argmin(0, 1) == 0


def test_empty_array_rejects_queries():
    st = SparseTable([])
    assert len(st) == 0
    with pytest.raises(ValueError):
        st.query(0, 0)
    with pytest.raises(IndexError):
        st.query(0, 1)


def test_bad_ranges_raise():
    st = SparseTable([1, 2, 3])
    with pytest.raises(ValueError):
        st.query(1, 1)
    with pytest.raises(IndexError):
        st.query(-1, 2)
    with pytest.raises(IndexError):
        st.query(0, 4)
    with pytest.raises(IndexError):
        st.query(2, 1)
    with pytest.raises(ValueError):
        st.argmin(2, 2)


def test_power_of_two_lengths():
    # Ranges whose length is exactly a power of two use one block
    # twice; the overlap is total and must still be exact.
    values = [9, 4, 6, 1, 8, 3, 7, 2]
    st = SparseTable(values)
    for length in (1, 2, 4, 8):
        for lo in range(0, 8 - length + 1):
            assert st.query(lo, lo + length) == min(values[lo:lo + length])


def test_input_is_copied():
    values = [5, 3, 8]
    st = SparseTable(values)
    values[1] = -100
    assert st.query(0, 3) == 3


def test_negative_and_float_values():
    st = SparseTable([-1.5, 2.25, -7.75, 0.0])
    assert st.query(0, 4) == -7.75
    assert st.query(1, 4) == -7.75
    assert st.query(0, 2) == -1.5


def test_one_shot_helpers():
    assert range_minimum([7, 2, 3, 0, 5], 1, 4) == 0
    assert range_gcd([12, 18, 30, 7], 0, 3) == 6
    assert range_gcd([12, 18, 30, 7], 0, 4) == 1


def test_cross_check_min_max_argmin_random():
    rng = random.Random(20261229)
    for _ in range(120):
        n = rng.randint(1, 60)
        values = [rng.randint(-50, 50) for _ in range(n)]
        st_min = SparseTable(values)
        st_max = SparseTable(values, op=max)
        for _ in range(40):
            lo = rng.randrange(n)
            hi = rng.randint(lo + 1, n)
            window = values[lo:hi]
            assert st_min.query(lo, hi) == min(window)
            assert st_max.query(lo, hi) == max(window)
            assert st_min.argmin(lo, hi) == lo + window.index(min(window))


def test_cross_check_gcd_random():
    rng = random.Random(1108)
    for _ in range(60):
        n = rng.randint(1, 40)
        values = [rng.randint(1, 500) for _ in range(n)]
        st = SparseTable(values, op=gcd)
        for _ in range(30):
            lo = rng.randrange(n)
            hi = rng.randint(lo + 1, n)
            expected = 0
            for v in values[lo:hi]:
                expected = gcd(expected, v)
            assert st.query(lo, hi) == expected


def test_large_array_queries():
    rng = random.Random(7)
    values = [rng.randint(0, 10**9) for _ in range(100_000)]
    st = SparseTable(values)
    assert st.query(0, len(values)) == min(values)
    for _ in range(200):
        lo = rng.randrange(len(values))
        hi = rng.randint(lo + 1, len(values))
        assert st.query(lo, hi) == min(values[lo:hi])
