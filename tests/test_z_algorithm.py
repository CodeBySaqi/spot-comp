import random

import pytest

from dsa.kmp import kmp_search
from dsa.z_algorithm import z_contains, z_function, z_search


def naive_search(text, pattern):
    """Reference implementation: every start index, checked by hand."""
    if not pattern:
        return list(range(len(text) + 1))
    return [
        i
        for i in range(len(text) - len(pattern) + 1)
        if text[i : i + len(pattern)] == pattern
    ]


def naive_z_function(s):
    """Reference Z-array: longest prefix match at each position, by hand."""
    n = len(s)
    z = [0] * n
    for i in range(1, n):
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
    return z


def test_z_function_classic():
    # Hand-checked: "aabcaabxaaaz" repeats its "aab" prefix at 4 and "aa" at 8.
    assert z_function("aabcaabxaaaz") == [0, 1, 0, 0, 3, 1, 0, 0, 2, 2, 1, 0]
    # All-same string: z[i] is just the remaining length.
    assert z_function("aaaaa") == [0, 4, 3, 2, 1]
    # Alternating string: only the even positions match the prefix.
    assert z_function("abababab") == [0, 0, 6, 0, 4, 0, 2, 0]


def test_z_function_edge_cases():
    assert z_function("") == []
    assert z_function("a") == [0]
    assert z_function("ab") == [0, 0]
    assert z_function("aa") == [0, 1]


def test_z_function_bounds_and_reference():
    # Every value stays inside the string, and the definition holds.
    rng = random.Random(7)
    for _ in range(30):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 40)))
        z = z_function(s)
        assert len(z) == len(s)
        assert z[0] == 0
        assert all(0 <= z[i] <= len(s) - i for i in range(len(s)))
        assert z == naive_z_function(s)


def test_classic_example():
    # The textbook example: "GCAGAGAG" occurs in the DNA string at 5.
    assert z_search("GCATCGCAGAGAGTATACAGTACG", "GCAGAGAG") == [5]
    # Same classic text KMP and Rabin-Karp use: the hit sits at 10.
    assert z_search("ABABDABACDABABCABAB", "ABABCABAB") == [10]


def test_overlapping_matches_all_reported():
    assert z_search("AAAAA", "AA") == [0, 1, 2, 3]
    assert z_search("AAAA", "AAA") == [0, 1]
    assert z_search("ABABABA", "ABA") == [0, 2, 4]


def test_no_match():
    assert z_search("hello world", "xyz") == []
    assert z_search("abc", "abcd") == []


def test_empty_pattern_matches_everywhere():
    assert z_search("abc", "") == [0, 1, 2, 3]
    assert z_search("", "") == [0]


def test_empty_text():
    assert z_search("", "a") == []


def test_pattern_equals_text():
    assert z_search("abc", "abc") == [0]
    assert z_search("aaaa", "aaaa") == [0]


def test_single_character_pattern():
    assert z_search("banana", "a") == [1, 3, 5]
    assert z_search("banana", "z") == []


def test_z_contains():
    assert z_contains("hello world", "world") is True
    assert z_contains("hello world", "xyz") is False
    assert z_contains("abc", "") is True
    assert z_contains("", "a") is False


def test_naive_cross_check_two_letter_texts():
    rng = random.Random(42)
    for _ in range(80):
        text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 30)))
        pattern = "".join(rng.choice("ab") for _ in range(rng.randint(0, 6)))
        assert z_search(text, pattern) == naive_search(text, pattern)


def test_naive_cross_check_word_texts():
    rng = random.Random(123)
    words = ["the", "quick", "brown", "fox", "lazy", "dog", "a", "an"]
    for _ in range(30):
        text = " ".join(rng.choice(words) for _ in range(rng.randint(1, 12)))
        pattern = rng.choice(words + ["the quick", "fox dog", "zzz"])
        assert z_search(text, pattern) == naive_search(text, pattern)


def test_kmp_cross_check():
    rng = random.Random(99)
    for _ in range(40):
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 50)))
        pattern = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 8)))
        assert z_search(text, pattern) == kmp_search(text, pattern)


def test_long_input():
    text = "ab" * 5000
    assert z_search(text, "babab") == [1 + 2 * k for k in range(4998)]
    assert z_search(text, "ababab") == [2 * k for k in range(4998)]
    assert z_search("x" * 10000 + "needle", "needle") == [10000]
