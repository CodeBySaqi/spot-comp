import itertools
import random

import pytest

from dsa.max_flow import Dinic, max_flow


def brute_min_cut(n, edges, source, sink):
    """Cheapest source/sink cut by enumerating every partition."""
    others = [i for i in range(n) if i not in (source, sink)]
    best = None
    for r in range(len(others) + 1):
        for subset in itertools.combinations(others, r):
            side = set(subset) | {source}
            cut = sum(c for u, v, c in edges if u in side and v not in side)
            best = cut if best is None else min(best, cut)
    return best


def test_textbook_network():
    # CLRS example: max flow is 23.
    edges = [
        (0, 1, 16), (0, 2, 13), (1, 2, 10), (2, 1, 4), (1, 3, 12),
        (3, 2, 9), (2, 4, 14), (4, 3, 7), (3, 5, 20), (4, 5, 4),
    ]
    assert max_flow(6, edges, 0, 5) == 23


def test_no_path_gives_zero():
    assert max_flow(3, [(0, 1, 5)], 0, 2) == 0
    assert max_flow(2, [], 0, 1) == 0


def test_single_edge_is_its_capacity():
    assert max_flow(2, [(0, 1, 7)], 0, 1) == 7


def test_parallel_edges_add_up():
    assert max_flow(2, [(0, 1, 3), (0, 1, 4)], 0, 1) == 7


def test_bottleneck_edge_limits_flow():
    edges = [(0, 1, 100), (1, 2, 3), (2, 3, 100)]
    assert max_flow(4, edges, 0, 3) == 3


def test_rerouting_through_residual_edges():
    # Greedy first path 0-1-2-3 would block the second unit; the
    # residual reverse edge lets Dinic reroute to reach flow 2.
    edges = [(0, 1, 1), (0, 2, 1), (1, 2, 1), (1, 3, 1), (2, 3, 1)]
    assert max_flow(4, edges, 0, 3) == 2


def test_float_capacities():
    edges = [(0, 1, 1.5), (1, 2, 2.5), (0, 2, 0.5)]
    assert max_flow(3, edges, 0, 2) == pytest.approx(2.0)


def test_self_loop_ignored():
    assert max_flow(2, [(0, 0, 99), (0, 1, 4)], 0, 1) == 4


def test_min_cut_partition_matches_flow_value():
    edges = [
        (0, 1, 16), (0, 2, 13), (1, 2, 10), (2, 1, 4), (1, 3, 12),
        (3, 2, 9), (2, 4, 14), (4, 3, 7), (3, 5, 20), (4, 5, 4),
    ]
    network = Dinic(6)
    for u, v, c in edges:
        network.add_edge(u, v, c)
    value = network.max_flow(0, 5)
    reachable, rest = network.min_cut(0)
    assert 0 in reachable and 5 in rest
    side = set(reachable)
    cut = sum(c for u, v, c in edges if u in side and v not in side)
    assert cut == value == 23


def test_matches_brute_force_min_cut_on_random_graphs():
    rng = random.Random(20261221)
    for _ in range(60):
        n = rng.randint(2, 8)
        edges = []
        for u in range(n):
            for v in range(n):
                if u != v and rng.random() < 0.35:
                    edges.append((u, v, rng.randint(0, 9)))
        assert max_flow(n, edges, 0, n - 1) == brute_min_cut(
            n, edges, 0, n - 1
        )


def test_layered_network_scales():
    # 20 layers of 10 nodes, fully connected between layers with
    # capacity 1: each layer boundary carries at most 10*10, but the
    # source/sink fans cap the flow at 10.
    layers, width = 20, 10
    n = 2 + layers * width
    source, sink = 0, n - 1

    def node(layer, i):
        return 1 + layer * width + i

    edges = []
    for i in range(width):
        edges.append((source, node(0, i), 1))
        edges.append((node(layers - 1, i), sink, 1))
    for layer in range(layers - 1):
        for i in range(width):
            for j in range(width):
                edges.append((node(layer, i), node(layer + 1, j), 1))
    assert max_flow(n, edges, source, sink) == width


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        Dinic(0)
    network = Dinic(2)
    with pytest.raises(ValueError):
        network.add_edge(0, 1, -1)
    with pytest.raises(ValueError):
        network.add_edge(0, 5, 1)
    with pytest.raises(ValueError):
        network.max_flow(0, 0)
