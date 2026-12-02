import random

import pytest

from dsa.kmp import kmp_search
from dsa.rabin_karp import rabin_karp_contains, rabin_karp_search, rolling_hash


def naive_search(text, pattern):
    """Reference implementation: every start index, checked by hand."""
    if not pattern:
        return list(range(len(text) + 1))
    return [
        i
        for i in range(len(text) - len(pattern) + 1)
        if text[i : i + len(pattern)] == pattern
    ]


def test_classic_example():
    # "ABABCABAB" occurs in "ABABDABACDABABCABAB" at index 10.
    assert rabin_karp_search("ABABDABACDABABCABAB", "ABABCABAB") == [10]


def test_overlapping_matches_all_reported():
    assert rabin_karp_search("AAAAA", "AA") == [0, 1, 2, 3]
    assert rabin_karp_search("ABABABA", "ABA") == [0, 2, 4]


def test_no_match():
    assert rabin_karp_search("hello world", "xyz") == []
    assert rabin_karp_search("abc", "abcd") == []


def test_empty_pattern_matches_everywhere():
    assert rabin_karp_search("abc", "") == [0, 1, 2, 3]
    assert rabin_karp_search("", "") == [0]


def test_empty_text():
    assert rabin_karp_search("", "a") == []
    assert rabin_karp_search("", "") == [0]


def test_pattern_equals_text():
    assert rabin_karp_search("abc", "abc") == [0]


def test_single_character_pattern():
    assert rabin_karp_search("banana", "a") == [1, 3, 5]


def test_repeated_prefix_pattern():
    # Same text KMP uses: "AABAAB" has the prefix "AAB" repeating, and
    # the match sits at index 6 in the full string; all three hits found.
    assert rabin_karp_search("AABAACAADAABAABA", "AABA") == [0, 9, 12]


def test_rolling_hash_values():
    # Hand-computed with base 257: hash("A") = 65,
    # hash("AB") = 65 * 257 + 66, hash("ABC") = hash("AB") * 257 + 67.
    assert rolling_hash("A") == 65
    assert rolling_hash("AB") == 65 * 257 + 66
    assert rolling_hash("ABC") == (65 * 257 + 66) * 257 + 67
    assert rolling_hash("") == 0
    # Rolling property: dropping the first char and shifting gives the
    # hash of the remaining suffix, e.g. hash("BC") from hash("ABC").
    assert (rolling_hash("ABC") - ord("A") * 257**2) * 257 % 1_000_000_007 == (
        rolling_hash("BC") * 257
    ) % 1_000_000_007


def test_matches_naive_on_random_texts():
    rng = random.Random(11)
    alphabet = "AB"
    for _ in range(60):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 30)))
        pattern = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 6)))
        assert rabin_karp_search(text, pattern) == naive_search(text, pattern)


def test_matches_naive_on_random_words():
    rng = random.Random(23)
    words = ["the", "quick", "brown", "fox", "a", "an", "the"]
    for _ in range(30):
        text = " ".join(rng.choice(words) for _ in range(rng.randint(0, 8)))
        pattern = rng.choice(words + ["zzz", "quick brown"])
        assert rabin_karp_search(text, pattern) == naive_search(text, pattern)


def test_matches_kmp_on_random_texts():
    # The two string searches in this repo must agree everywhere.
    rng = random.Random(31)
    alphabet = "ABC"
    for _ in range(40):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 40)))
        pattern = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        assert rabin_karp_search(text, pattern) == kmp_search(text, pattern)


def test_large_input():
    text = "ab" * 5000  # 10,000 characters
    assert rabin_karp_search(text, "abab") == list(range(0, 9997, 2))
    assert rabin_karp_search(text, "ba") == list(range(1, 9999, 2))
    assert rabin_karp_search(text, "xyz") == []


def test_rabin_karp_contains():
    assert rabin_karp_contains("hello world", "world")
    assert not rabin_karp_contains("hello world", "mars")
    assert rabin_karp_contains("abc", "")
