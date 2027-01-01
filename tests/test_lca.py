"""Tests for dsa.lca: hand-checked trees plus naive cross-checks."""

import random

import pytest

from dsa.lca import LowestCommonAncestor


def naive_lca(parent, u, v):
    ancestors = set()
    while u != -1:
        ancestors.add(u)
        u = parent[u]
    while v not in ancestors:
        v = parent[v]
    return v


def naive_depth(parent, node):
    depth = 0
    while parent[node] != -1:
        node = parent[node]
        depth += 1
    return depth


#        0
#      /   \
#     1     2
#    / \     \
#   3   4     5
#  /
# 6
PARENT = [-1, 0, 0, 1, 1, 2, 3]


def test_hand_checked_tree():
    tree = LowestCommonAncestor(PARENT)
    assert tree.root == 0
    assert len(tree) == 7
    assert tree.lca(6, 4) == 1
    assert tree.lca(6, 5) == 0
    assert tree.lca(3, 4) == 1
    assert tree.lca(5, 2) == 2
    assert tree.lca(6, 6) == 6
    assert tree.lca(0, 6) == 0


def test_depth_and_distance():
    tree = LowestCommonAncestor(PARENT)
    assert [tree.depth(i) for i in range(7)] == [0, 1, 1, 2, 2, 2, 3]
    assert tree.distance(6, 5) == 5
    assert tree.distance(6, 4) == 3
    assert tree.distance(4, 4) == 0
    assert tree.distance(0, 6) == 3


def test_is_ancestor():
    tree = LowestCommonAncestor(PARENT)
    assert tree.is_ancestor(1, 6)
    assert tree.is_ancestor(6, 6)
    assert tree.is_ancestor(0, 5)
    assert not tree.is_ancestor(2, 6)
    assert not tree.is_ancestor(6, 1)
    assert not tree.is_ancestor(3, 4)


def test_kth_ancestor():
    tree = LowestCommonAncestor(PARENT)
    assert tree.kth_ancestor(6, 0) == 6
    assert tree.kth_ancestor(6, 1) == 3
    assert tree.kth_ancestor(6, 3) == 0
    assert tree.kth_ancestor(6, 4) == -1
    assert tree.kth_ancestor(0, 1) == -1
    with pytest.raises(ValueError):
        tree.kth_ancestor(6, -1)


def test_single_node():
    tree = LowestCommonAncestor([-1])
    assert tree.lca(0, 0) == 0
    assert tree.depth(0) == 0
    assert tree.distance(0, 0) == 0
    assert tree.kth_ancestor(0, 5) == -1


def test_chain():
    n = 1000
    tree = LowestCommonAncestor([-1] + list(range(n - 1)))
    assert tree.lca(999, 500) == 500
    assert tree.lca(999, 0) == 0
    assert tree.depth(999) == 999
    assert tree.distance(999, 1) == 998
    assert tree.kth_ancestor(999, 999) == 0
    assert tree.kth_ancestor(999, 1000) == -1


def test_root_not_at_index_zero():
    # Root is node 2; 0 and 1 hang under it, 3 under 0.
    tree = LowestCommonAncestor([2, 2, -1, 0])
    assert tree.root == 2
    assert tree.lca(3, 1) == 2
    assert tree.lca(3, 0) == 0
    assert tree.depth(3) == 2


def test_invalid_parent_arrays():
    with pytest.raises(ValueError):
        LowestCommonAncestor([])
    with pytest.raises(ValueError):
        LowestCommonAncestor([-1, -1])  # two roots
    with pytest.raises(ValueError):
        LowestCommonAncestor([1, 0])  # no root (cycle)
    with pytest.raises(ValueError):
        LowestCommonAncestor([-1, 5])  # parent out of range
    with pytest.raises(ValueError):
        LowestCommonAncestor([-1, 1])  # self-parent
    with pytest.raises(ValueError):
        LowestCommonAncestor([-1, 0, 3, 2])  # detached cycle 2 <-> 3


def test_node_out_of_range():
    tree = LowestCommonAncestor(PARENT)
    with pytest.raises(IndexError):
        tree.lca(0, 7)
    with pytest.raises(IndexError):
        tree.depth(-1)


def test_random_trees_against_naive():
    rng = random.Random(42)
    for _ in range(60):
        n = rng.randint(1, 120)
        parent = [-1] + [rng.randrange(i) for i in range(1, n)]
        tree = LowestCommonAncestor(parent)
        for _ in range(40):
            u, v = rng.randrange(n), rng.randrange(n)
            w = naive_lca(parent, u, v)
            assert tree.lca(u, v) == w
            assert tree.depth(u) == naive_depth(parent, u)
            assert tree.distance(u, v) == (
                naive_depth(parent, u)
                + naive_depth(parent, v)
                - 2 * naive_depth(parent, w)
            )
            assert tree.is_ancestor(w, u) and tree.is_ancestor(w, v)


def test_random_kth_ancestor_against_naive():
    rng = random.Random(7)
    for _ in range(40):
        n = rng.randint(1, 80)
        parent = [-1] + [rng.randrange(i) for i in range(1, n)]
        tree = LowestCommonAncestor(parent)
        for _ in range(30):
            node, k = rng.randrange(n), rng.randint(0, n + 2)
            expected = node
            for _ in range(k):
                if expected == -1:
                    break
                expected = parent[expected]
            assert tree.kth_ancestor(node, k) == expected


def test_large_tree():
    rng = random.Random(1)
    n = 50_000
    parent = [-1] + [rng.randrange(i) for i in range(1, n)]
    tree = LowestCommonAncestor(parent)
    for _ in range(200):
        u, v = rng.randrange(n), rng.randrange(n)
        assert tree.lca(u, v) == naive_lca(parent, u, v)
