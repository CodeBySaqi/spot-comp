"""AVL tree: a self-balancing binary search tree in O(log n) per operation.

Classic ARIN-1108 data-structure problem: a plain binary search tree is
only as fast as it is balanced, and inserting already-sorted keys --
the most natural input there is -- degenerates it into a linked list
with O(n) lookups. An AVL tree fixes that by keeping, at every node,
the heights of the left and right subtrees within one of each other.
Whenever an insert or delete breaks that rule, a rotation (a constant
number of pointer swaps) restores it, so the height stays O(log n)
and search, insert, and delete all stay O(log n) in the worst case,
not just on average.

Each node caches its subtree height, so checking the balance factor
after an update is O(1) per level on the way back up the recursion.
Keys must be mutually comparable; duplicates are not stored twice --
``insert`` and ``delete`` report whether the set of keys changed.
"""

from typing import Iterable, Iterator, Optional


class _Node:
    __slots__ = ("key", "left", "right", "height")

    def __init__(self, key):
        self.key = key
        self.left: Optional["_Node"] = None
        self.right: Optional["_Node"] = None
        self.height = 1


def _height(node: Optional[_Node]) -> int:
    return node.height if node is not None else 0


def _balance(node: _Node) -> int:
    return _height(node.left) - _height(node.right)


def _refresh(node: _Node) -> None:
    node.height = 1 + max(_height(node.left), _height(node.right))


def _rotate_right(y: _Node) -> _Node:
    x = y.left
    y.left = x.right
    x.right = y
    _refresh(y)
    _refresh(x)
    return x


def _rotate_left(x: _Node) -> _Node:
    y = x.right
    x.right = y.left
    y.left = x
    _refresh(x)
    _refresh(y)
    return y


def _rebalance(node: _Node) -> _Node:
    _refresh(node)
    balance = _balance(node)
    if balance > 1:  # left-heavy
        if _balance(node.left) < 0:  # left-right case
            node.left = _rotate_left(node.left)
        return _rotate_right(node)
    if balance < -1:  # right-heavy
        if _balance(node.right) > 0:  # right-left case
            node.right = _rotate_right(node.right)
        return _rotate_left(node)
    return node


class AVLTree:
    """Ordered set of comparable keys with worst-case O(log n) updates."""

    def __init__(self, keys: Optional[Iterable] = None):
        self._root: Optional[_Node] = None
        self._size = 0
        if keys is not None:
            for key in keys:
                self.insert(key)

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key) -> bool:
        node = self._root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def __iter__(self) -> Iterator:
        """Yield keys in sorted order (in-order traversal)."""
        stack = []
        node = self._root
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            yield node.key
            node = node.right

    @property
    def height(self) -> int:
        """Height of the tree; 0 when empty, 1 for a single key."""
        return _height(self._root)

    def insert(self, key) -> bool:
        """Add ``key``; return False (and change nothing) if already present."""
        if key in self:
            return False
        self._root = self._insert(self._root, key)
        self._size += 1
        return True

    def _insert(self, node: Optional[_Node], key) -> _Node:
        if node is None:
            return _Node(key)
        if key < node.key:
            node.left = self._insert(node.left, key)
        else:
            node.right = self._insert(node.right, key)
        return _rebalance(node)

    def delete(self, key) -> bool:
        """Remove ``key``; return False (and change nothing) if absent."""
        if key not in self:
            return False
        self._root = self._delete(self._root, key)
        self._size -= 1
        return True

    def _delete(self, node: _Node, key) -> Optional[_Node]:
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # Two children: copy the in-order successor's key up, then
            # delete the successor (which has no left child) below.
            successor = node.right
            while successor.left is not None:
                successor = successor.left
            node.key = successor.key
            node.right = self._delete(node.right, successor.key)
        return _rebalance(node)

    def min(self):
        """Smallest key; raises ValueError on an empty tree."""
        if self._root is None:
            raise ValueError("min() on an empty AVLTree")
        node = self._root
        while node.left is not None:
            node = node.left
        return node.key

    def max(self):
        """Largest key; raises ValueError on an empty tree."""
        if self._root is None:
            raise ValueError("max() on an empty AVLTree")
        node = self._root
        while node.right is not None:
            node = node.right
        return node.key

    def floor(self, key):
        """Largest stored key <= ``key``, or None if there is none."""
        best = None
        node = self._root
        while node is not None:
            if key == node.key:
                return node.key
            if key < node.key:
                node = node.left
            else:
                best = node.key
                node = node.right
        return best

    def ceiling(self, key):
        """Smallest stored key >= ``key``, or None if there is none."""
        best = None
        node = self._root
        while node is not None:
            if key == node.key:
                return node.key
            if key > node.key:
                node = node.right
            else:
                best = node.key
                node = node.left
        return best
