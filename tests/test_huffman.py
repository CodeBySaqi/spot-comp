"""Tests for dsa.huffman: round trips, prefix-freeness, optimality."""

import random
import string

import pytest

from dsa.huffman import HuffmanCodec, build_codebook


def test_empty_and_nonpositive_frequencies():
    assert build_codebook({}) == {}
    assert build_codebook({"a": 0, "b": -3}) == {}
    codec = HuffmanCodec({})
    assert codec.encode([]) == ""
    assert codec.decode("") == []
    with pytest.raises(ValueError):
        codec.decode("0")


def test_single_symbol():
    codec = HuffmanCodec.from_text("aaaa")
    assert codec.codes == {"a": "0"}
    assert codec.encode("aaa") == "000"
    assert codec.decode("000") == ["a", "a", "a"]
    with pytest.raises(ValueError):
        codec.decode("001")


def test_classic_textbook_example():
    # CLRS frequencies: optimal total is 224 bits for 100 symbols.
    freq = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}
    codec = HuffmanCodec(freq)
    assert codec.encoded_size(freq) == 224
    assert codec.codes["a"] == "0"  # most frequent gets the shortest code


def test_round_trip_text():
    text = "the quick brown fox jumps over the lazy dog" * 5
    codec = HuffmanCodec.from_text(text)
    assert "".join(codec.decode(codec.encode(text))) == text


def test_round_trip_non_string_symbols():
    data = [1, 2, 2, 3, 3, 3, (4, 5), (4, 5), (4, 5), (4, 5)]
    codec = HuffmanCodec.from_text(data)
    assert codec.decode(codec.encode(data)) == data


def test_unknown_symbol_raises():
    codec = HuffmanCodec.from_text("abc")
    with pytest.raises(KeyError):
        codec.encode("abcd")


def test_decode_rejects_garbage_and_truncation():
    codec = HuffmanCodec({"a": 10, "b": 1, "c": 1})
    with pytest.raises(ValueError):
        codec.decode("02")
    # Drop the last bit of a multi-bit code: must not silently decode.
    bits = codec.encode("b")
    assert len(bits) > 1
    with pytest.raises(ValueError):
        codec.decode(bits[:-1])


def test_codes_are_prefix_free():
    rng = random.Random(42)
    for _ in range(60):
        freq = {ch: rng.randint(1, 100) for ch in string.ascii_lowercase[:rng.randint(2, 26)]}
        codes = sorted(build_codebook(freq).values())
        for i, code in enumerate(codes):
            for other in codes[i + 1:]:
                assert not other.startswith(code)


def test_more_frequent_never_longer_code():
    rng = random.Random(7)
    for _ in range(60):
        freq = {i: rng.randint(1, 500) for i in range(rng.randint(2, 30))}
        codes = build_codebook(freq)
        for a in freq:
            for b in freq:
                if freq[a] > freq[b]:
                    assert len(codes[a]) <= len(codes[b])


def _brute_force_optimal_size(freq):
    """Optimal weighted path length by trying every full binary tree shape.

    Only feasible for tiny alphabets; assigns the largest frequencies to
    the shallowest leaves of each shape, which is optimal for that shape.
    """
    freqs = sorted(freq.values(), reverse=True)
    n = len(freqs)
    if n <= 1:
        return freqs[0] if freqs else 0

    def leaf_depths(k):
        # All multisets of leaf depths for a full binary tree with k leaves.
        if k == 1:
            yield [0]
            return
        for left in range(1, k):
            for dl in leaf_depths(left):
                for dr in leaf_depths(k - left):
                    yield [d + 1 for d in dl] + [d + 1 for d in dr]

    best = None
    for depths in leaf_depths(n):
        depths.sort()
        size = sum(f * d for f, d in zip(freqs, depths))
        if best is None or size < best:
            best = size
    return best


def test_optimal_against_brute_force_small_alphabets():
    rng = random.Random(99)
    for _ in range(40):
        freq = {i: rng.randint(1, 50) for i in range(rng.randint(2, 7))}
        codec = HuffmanCodec(freq)
        assert codec.encoded_size(freq) == _brute_force_optimal_size(freq)


def test_beats_fixed_width_on_skewed_text():
    text = "a" * 900 + "b" * 90 + "c" * 9 + "d"
    codec = HuffmanCodec.from_text(text)
    assert len(codec.encode(text)) < len(text) * 2  # fixed width = 2 bits


def test_large_input_round_trip():
    rng = random.Random(1234)
    alphabet = string.ascii_letters + string.digits
    weights = [1.0 / (i + 1) for i in range(len(alphabet))]
    text = "".join(rng.choices(alphabet, weights=weights, k=50_000))
    codec = HuffmanCodec.from_text(text)
    assert "".join(codec.decode(codec.encode(text))) == text
