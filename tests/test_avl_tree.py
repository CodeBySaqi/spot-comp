import math
import random

import pytest

from dsa.avl_tree import AVLTree


def test_empty_tree():
    tree = AVLTree()
    assert len(tree) == 0
    assert tree.height == 0
    assert list(tree) == []
    assert 1 not in tree
    assert tree.floor(1) is None
    assert tree.ceiling(1) is None
    assert tree.delete(1) is False
    with pytest.raises(ValueError):
        tree.min()
    with pytest.raises(ValueError):
        tree.max()


def test_single_key():
    tree = AVLTree([42])
    assert len(tree) == 1
    assert tree.height == 1
    assert 42 in tree
    assert tree.min() == tree.max() == 42
    assert tree.delete(42) is True
    assert len(tree) == 0
    assert tree.height == 0


def test_insert_reports_duplicates():
    tree = AVLTree()
    assert tree.insert(7) is True
    assert tree.insert(7) is False
    assert len(tree) == 1


@pytest.mark.parametrize(
    "keys",
    [
        [30, 20, 10],  # left-left: single right rotation
        [10, 20, 30],  # right-right: single left rotation
        [30, 10, 20],  # left-right: double rotation
        [10, 30, 20],  # right-left: double rotation
    ],
)
def test_each_rotation_case_balances_to_height_two(keys):
    tree = AVLTree(keys)
    assert list(tree) == [10, 20, 30]
    assert tree.height == 2
    assert tree._root.key == 20


def test_sorted_insert_stays_balanced():
    # The input that degenerates a plain BST into a linked list.
    tree = AVLTree(range(1, 1001))
    assert list(tree) == list(range(1, 1001))
    # AVL height bound: about 1.44 * log2(n + 2).
    assert tree.height <= math.ceil(1.44 * math.log2(1002))


def test_reverse_sorted_insert_stays_balanced():
    tree = AVLTree(range(1000, 0, -1))
    assert list(tree) == list(range(1, 1001))
    assert tree.height <= math.ceil(1.44 * math.log2(1002))


def test_delete_leaf_one_child_and_two_children():
    tree = AVLTree([50, 30, 70, 20, 40, 60, 80])
    assert tree.delete(20) is True  # leaf
    assert tree.delete(30) is True  # one child (40)
    assert tree.delete(50) is True  # two children: successor takes over
    assert list(tree) == [40, 60, 70, 80]
    assert tree.delete(50) is False
    assert len(tree) == 4


def test_delete_everything_in_sorted_order():
    tree = AVLTree(range(100))
    for key in range(100):
        assert tree.delete(key) is True
        assert list(tree) == list(range(key + 1, 100))
    assert tree.height == 0


def test_min_max_floor_ceiling():
    tree = AVLTree([10, 20, 30, 40])
    assert tree.min() == 10
    assert tree.max() == 40
    assert tree.floor(25) == 20
    assert tree.floor(20) == 20
    assert tree.floor(5) is None
    assert tree.ceiling(25) == 30
    assert tree.ceiling(30) == 30
    assert tree.ceiling(45) is None


def test_string_keys():
    tree = AVLTree(["pear", "apple", "kiwi", "banana"])
    assert list(tree) == ["apple", "banana", "kiwi", "pear"]
    assert tree.floor("mango") == "kiwi"
    assert tree.ceiling("mango") == "pear"


def test_random_operations_match_a_plain_set():
    rng = random.Random(20261221)
    tree = AVLTree()
    reference = set()
    for _ in range(600):
        key = rng.randrange(200)
        if rng.random() < 0.55:
            assert tree.insert(key) == (key not in reference)
            reference.add(key)
        else:
            assert tree.delete(key) == (key in reference)
            reference.discard(key)
        assert len(tree) == len(reference)
        assert (key in tree) == (key in reference)
    assert list(tree) == sorted(reference)
    if reference:
        assert tree.height <= math.ceil(1.44 * math.log2(len(reference) + 2))
