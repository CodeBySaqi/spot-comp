"""Maximum flow (Dinic's algorithm): how much can a network carry?

Classic ARIN-1108 graph problem: pipes, roads, or bandwidth links
each have a capacity, and we want the largest total flow that can get
from a source to a sink without exceeding any capacity. By the
max-flow/min-cut theorem that value equals the capacity of the
cheapest set of edges whose removal disconnects source from sink --
the bottleneck of the network.

Dinic's algorithm works in phases. Each phase builds a level graph by
breadth-first search (only edges that move one level farther from the
source), then pushes a blocking flow through it with depth-first
search, never revisiting a saturated edge in the same phase thanks to
the current-arc pointer. Each phase strictly increases the shortest
augmenting-path length, so there are at most V phases and the total
running time is O(V^2 E) -- far better in practice than augmenting one
path at a time.

Every directed edge is stored together with a residual reverse edge
whose capacity grows as flow is pushed. That reverse edge is what
lets later phases undo a bad earlier routing decision, which is the
whole trick behind augmenting-path methods.

Capacities may be ints or floats and must be non-negative. Parallel
edges and self-loops are accepted (a self-loop can never carry useful
flow). Nodes are numbered 0 .. n-1.
"""

from collections import deque
from typing import List, Tuple, Union

Number = Union[int, float]


class _Edge:
    __slots__ = ("to", "rev", "cap")

    def __init__(self, to: int, rev: int, cap: Number) -> None:
        self.to = to
        self.rev = rev  # index of the residual edge in graph[to]
        self.cap = cap  # remaining capacity


class Dinic:
    """Maximum flow in a directed capacitated network.

    >>> flow = Dinic(4)
    >>> for u, v, c in [(0, 1, 10), (0, 2, 10), (1, 3, 10),
    ...                 (2, 3, 10), (1, 2, 5)]:
    ...     flow.add_edge(u, v, c)
    >>> flow.max_flow(0, 3)
    20
    """

    def __init__(self, n: int) -> None:
        if n <= 0:
            raise ValueError("n must be positive")
        self.n = n
        self.graph: List[List[_Edge]] = [[] for _ in range(n)]

    def add_edge(self, u: int, v: int, cap: Number) -> None:
        """Add a directed edge u -> v with capacity ``cap``."""
        self._check_node(u)
        self._check_node(v)
        if cap < 0:
            raise ValueError("capacity must be non-negative")
        forward = _Edge(v, len(self.graph[v]), cap)
        backward = _Edge(u, len(self.graph[u]), 0)
        self.graph[u].append(forward)
        self.graph[v].append(backward)

    def max_flow(self, source: int, sink: int) -> Number:
        """Largest flow value routable from ``source`` to ``sink``.

        Note this consumes residual capacities, so call it once per
        network (build a fresh Dinic to ask again).
        """
        self._check_node(source)
        self._check_node(sink)
        if source == sink:
            raise ValueError("source and sink must differ")
        total: Number = 0
        infinity = float("inf")
        while True:
            level = self._levels(source)
            if level[sink] < 0:
                return total
            # Current-arc pointers: edges before it[u] are saturated
            # or dead ends for the rest of this phase.
            it = [0] * self.n
            while True:
                pushed = self._push(source, sink, infinity, level, it)
                if not pushed:
                    break
                total += pushed

    def min_cut(self, source: int) -> Tuple[List[int], List[int]]:
        """Partition (reachable, rest) after ``max_flow`` has run.

        Nodes still reachable from the source in the residual graph
        form the source side of a minimum cut; every original edge
        crossing to the other side is saturated.
        """
        self._check_node(source)
        seen = [False] * self.n
        stack = [source]
        seen[source] = True
        while stack:
            u = stack.pop()
            for edge in self.graph[u]:
                if edge.cap > 0 and not seen[edge.to]:
                    seen[edge.to] = True
                    stack.append(edge.to)
        reachable = [i for i in range(self.n) if seen[i]]
        rest = [i for i in range(self.n) if not seen[i]]
        return reachable, rest

    # -- internals ---------------------------------------------------

    def _levels(self, source: int) -> List[int]:
        level = [-1] * self.n
        level[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for edge in self.graph[u]:
                if edge.cap > 0 and level[edge.to] < 0:
                    level[edge.to] = level[u] + 1
                    queue.append(edge.to)
        return level

    def _push(self, u: int, sink: int, flow: Number,
              level: List[int], it: List[int]) -> Number:
        if u == sink:
            return flow
        while it[u] < len(self.graph[u]):
            edge = self.graph[u][it[u]]
            if edge.cap > 0 and level[edge.to] == level[u] + 1:
                pushed = self._push(
                    edge.to, sink, min(flow, edge.cap), level, it
                )
                if pushed:
                    edge.cap -= pushed
                    self.graph[edge.to][edge.rev].cap += pushed
                    return pushed
            it[u] += 1
        return 0

    def _check_node(self, node: int) -> None:
        if not 0 <= node < self.n:
            raise ValueError(f"node {node} out of range 0..{self.n - 1}")


def max_flow(n: int, edges: List[Tuple[int, int, Number]],
             source: int, sink: int) -> Number:
    """Convenience wrapper: build a network from ``edges`` and solve."""
    network = Dinic(n)
    for u, v, cap in edges:
        network.add_edge(u, v, cap)
    return network.max_flow(source, sink)
