"""Huffman coding: optimal prefix-free compression from frequencies.

Classic ARIN-1108 greedy problem: frequent symbols should get short
bit codes, rare ones long codes, and no code may be a prefix of
another (otherwise decoding is ambiguous). Huffman's algorithm builds
the optimal such code by repeatedly merging the two least frequent
nodes into a parent whose frequency is their sum -- a min-heap gives
each merge in O(log n), so building the tree is O(n log n) for n
distinct symbols.

The greedy choice is safe by the exchange argument: in some optimal
tree the two rarest symbols sit as siblings at maximum depth, so
merging them first never hurts. The resulting code minimises the
weighted path length, i.e. the total encoded size for the given
frequencies -- no other prefix code for the same alphabet does better.

Codes are returned as strings of ``"0"``/``"1"`` for readability; a
real compressor would pack them into bytes. A single distinct symbol
gets the code ``"0"`` (a one-symbol alphabet still needs a bit per
symbol here so the length survives the round trip).
"""

import heapq
import itertools
from collections import Counter
from typing import Dict, Hashable, Iterable, Mapping, Optional, Tuple

Symbol = Hashable


class _Node:
    __slots__ = ("symbol", "left", "right")

    def __init__(self, symbol=None, left=None, right=None):
        self.symbol = symbol
        self.left = left
        self.right = right

    @property
    def is_leaf(self) -> bool:
        return self.left is None and self.right is None


def _build_tree(frequencies: Mapping[Symbol, float]) -> Optional[_Node]:
    """Merge least-frequent nodes until one root remains (None if empty)."""
    # (frequency, tie-breaker, node): the counter keeps heap comparisons
    # off the nodes themselves and makes equal-frequency merges stable.
    counter = itertools.count()
    heap = [
        (freq, next(counter), _Node(symbol=symbol))
        for symbol, freq in frequencies.items()
        if freq > 0
    ]
    if not heap:
        return None
    heapq.heapify(heap)
    while len(heap) > 1:
        freq_a, _, node_a = heapq.heappop(heap)
        freq_b, _, node_b = heapq.heappop(heap)
        merged = _Node(left=node_a, right=node_b)
        heapq.heappush(heap, (freq_a + freq_b, next(counter), merged))
    return heap[0][2]


def build_codebook(frequencies: Mapping[Symbol, float]) -> Dict[Symbol, str]:
    """Return the optimal prefix code for the given symbol frequencies.

    Symbols with zero or negative frequency are left out. An empty
    (or all-non-positive) mapping gives an empty codebook; a single
    symbol maps to ``"0"``.
    """
    root = _build_tree(frequencies)
    if root is None:
        return {}
    if root.is_leaf:
        return {root.symbol: "0"}
    codes: Dict[Symbol, str] = {}
    stack = [(root, "")]
    while stack:
        node, prefix = stack.pop()
        if node.is_leaf:
            codes[node.symbol] = prefix
        else:
            stack.append((node.right, prefix + "1"))
            stack.append((node.left, prefix + "0"))
    return codes


class HuffmanCodec:
    """Encode/decode symbol sequences with a Huffman code.

    Build from a sample (``HuffmanCodec.from_text``) or directly from
    frequencies. ``encode`` raises ``KeyError`` for a symbol that was
    not in the training data; ``decode`` raises ``ValueError`` on a
    bit string that is not a valid encoding (bad characters, or a
    truncated final code).
    """

    def __init__(self, frequencies: Mapping[Symbol, float]):
        self._frequencies = {s: f for s, f in frequencies.items() if f > 0}
        self.codes = build_codebook(self._frequencies)
        self._root = _build_tree(self._frequencies)

    @classmethod
    def from_text(cls, text: Iterable[Symbol]) -> "HuffmanCodec":
        return cls(Counter(text))

    def encode(self, symbols: Iterable[Symbol]) -> str:
        return "".join(self.codes[symbol] for symbol in symbols)

    def decode(self, bits: str) -> list:
        if not bits:
            return []
        if self._root is None:
            raise ValueError("cannot decode with an empty codebook")
        if self._root.is_leaf:
            if set(bits) != {"0"}:
                raise ValueError("invalid bit string for single-symbol code")
            return [self._root.symbol] * len(bits)
        out = []
        node = self._root
        for bit in bits:
            if bit == "0":
                node = node.left
            elif bit == "1":
                node = node.right
            else:
                raise ValueError(f"invalid bit {bit!r}: expected '0' or '1'")
            if node.is_leaf:
                out.append(node.symbol)
                node = self._root
        if node is not self._root:
            raise ValueError("truncated bit string: ends mid-code")
        return out

    def encoded_size(self, frequencies: Mapping[Symbol, float]) -> float:
        """Total bits to encode a corpus with these symbol frequencies."""
        return sum(freq * len(self.codes[symbol])
                   for symbol, freq in frequencies.items() if freq > 0)
