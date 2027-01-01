"""Lowest common ancestor queries with binary lifting.

Given a rooted tree, the lowest common ancestor (LCA) of two nodes is
the deepest node that is an ancestor of both.  Walking parent pointers
answers a query in O(depth), which is O(n) on a chain.  Binary lifting
precomputes, for every node, its 2^k-th ancestor for each k, so any
upward jump decomposes into powers of two and a query costs O(log n)
after O(n log n) preprocessing.

The tree is given as a parent array: ``parent[root] == -1`` and every
other entry is the index of that node's parent.  Construction validates
that the array really is one tree -- exactly one root, every parent in
range, and every node reachable from the root (which also rules out
cycles, since a cycle component has no path to the root).

Besides ``lca`` itself, the same table gives ``kth_ancestor``,
``is_ancestor`` (via entry/exit times from one DFS) and ``distance``
in edges, all in O(log n) or better.
"""

from typing import List, Sequence


class LowestCommonAncestor:
    """Binary-lifting LCA over a tree given as a parent array."""

    def __init__(self, parent: Sequence[int]) -> None:
        n = len(parent)
        if n == 0:
            raise ValueError("parent array must not be empty")
        roots = [i for i, p in enumerate(parent) if p == -1]
        if len(roots) != 1:
            raise ValueError(
                f"expected exactly one root (parent == -1), got {len(roots)}"
            )
        for i, p in enumerate(parent):
            if p < -1 or p >= n:
                raise ValueError(f"parent[{i}] = {p} is out of range")
            if p == i:
                raise ValueError(f"node {i} is its own parent")
        self.root = roots[0]
        self._n = n

        children: List[List[int]] = [[] for _ in range(n)]
        for i, p in enumerate(parent):
            if p != -1:
                children[p].append(i)

        # Iterative DFS from the root: depth, entry/exit times for the
        # ancestor test, and a reachability check in one pass.
        self._depth = [0] * n
        self._tin = [0] * n
        self._tout = [0] * n
        timer = 0
        visited = 0
        stack = [(self.root, iter(children[self.root]))]
        self._tin[self.root] = timer
        timer += 1
        visited += 1
        while stack:
            node, it = stack[-1]
            advanced = False
            for child in it:
                self._depth[child] = self._depth[node] + 1
                self._tin[child] = timer
                timer += 1
                visited += 1
                stack.append((child, iter(children[child])))
                advanced = True
                break
            if not advanced:
                self._tout[node] = timer
                timer += 1
                stack.pop()
        if visited != n:
            raise ValueError(
                "parent array is not a single tree: "
                f"{n - visited} node(s) unreachable from the root"
            )

        # up[k][v] = the 2^k-th ancestor of v, or -1 above the root.
        levels = max(1, n.bit_length())
        up = [list(parent)]
        for _ in range(1, levels):
            prev = up[-1]
            up.append([prev[prev[v]] if prev[v] != -1 else -1 for v in range(n)])
        self._up = up

    def __len__(self) -> int:
        return self._n

    def _check(self, node: int) -> None:
        if not 0 <= node < self._n:
            raise IndexError(f"node {node} out of range for {self._n} nodes")

    def depth(self, node: int) -> int:
        """Depth of ``node`` (the root is depth 0)."""
        self._check(node)
        return self._depth[node]

    def is_ancestor(self, ancestor: int, node: int) -> bool:
        """True if ``ancestor`` lies on the path from the root to ``node``."""
        self._check(ancestor)
        self._check(node)
        return (
            self._tin[ancestor] <= self._tin[node]
            and self._tout[node] <= self._tout[ancestor]
        )

    def kth_ancestor(self, node: int, k: int) -> int:
        """The ancestor ``k`` edges above ``node``, or -1 if past the root."""
        self._check(node)
        if k < 0:
            raise ValueError("k must be non-negative")
        bit = 0
        while k and node != -1:
            if k & 1:
                node = self._up[bit][node]
            k >>= 1
            bit += 1
        return node

    def lca(self, u: int, v: int) -> int:
        """Deepest node that is an ancestor of both ``u`` and ``v``."""
        self._check(u)
        self._check(v)
        if self.is_ancestor(u, v):
            return u
        if self.is_ancestor(v, u):
            return v
        # Lift u to just below the LCA: take every jump that does not
        # land on an ancestor of v, largest first.
        for k in range(len(self._up) - 1, -1, -1):
            anc = self._up[k][u]
            if anc != -1 and not self.is_ancestor(anc, v):
                u = anc
        return self._up[0][u]

    def distance(self, u: int, v: int) -> int:
        """Number of edges on the path between ``u`` and ``v``."""
        w = self.lca(u, v)
        return self._depth[u] + self._depth[v] - 2 * self._depth[w]
