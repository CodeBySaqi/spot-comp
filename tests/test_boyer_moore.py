import random

import pytest

from dsa.boyer_moore import (
    bad_character_table,
    boyer_moore_contains,
    boyer_moore_search,
    good_suffix_table,
)
from dsa.kmp import kmp_search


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
    # The textbook example: "GCAGAGAG" occurs in the DNA string at 5.
    assert boyer_moore_search("GCATCGCAGAGAGTATACAGTACG", "GCAGAGAG") == [5]
    # Same classic text KMP and Rabin-Karp use: the hit sits at 10.
    assert boyer_moore_search("ABABDABACDABABCABAB", "ABABCABAB") == [10]


def test_overlapping_matches_all_reported():
    assert boyer_moore_search("AAAAA", "AA") == [0, 1, 2, 3]
    assert boyer_moore_search("AAAA", "AAA") == [0, 1]
    assert boyer_moore_search("ABABABA", "ABA") == [0, 2, 4]


def test_no_match():
    assert boyer_moore_search("hello world", "xyz") == []
    assert boyer_moore_search("abc", "abcd") == []


def test_empty_pattern_matches_everywhere():
    assert boyer_moore_search("abc", "") == [0, 1, 2, 3]
    assert boyer_moore_search("", "") == [0]


def test_empty_text():
    assert boyer_moore_search("", "a") == []
    assert boyer_moore_search("", "") == [0]


def test_pattern_equals_text():
    assert boyer_moore_search("abc", "abc") == [0]


def test_single_character_pattern():
    assert boyer_moore_search("banana", "a") == [1, 3, 5]


def test_bad_character_table():
    # Each character maps to its LAST occurrence in the pattern.
    assert bad_character_table("ABCA") == {"A": 3, "B": 1, "C": 2}
    assert bad_character_table("") == {}
    assert bad_character_table("AAAA") == {"A": 3}


def test_good_suffix_table():
    # "AAAA": after a full match the pattern slides by 1 (overlaps),
    # and a mismatch at the last position slides the whole window.
    assert good_suffix_table("AAAA") == [1, 2, 3, 4]
    # "ABC": no border and no repeated suffix, so every mismatch
    # slides the whole pattern; the last slot is 1 because the
    # single-character suffix "C" re-occurs nowhere.
    assert good_suffix_table("ABC") == [3, 3, 1]
    assert good_suffix_table("A") == [1]
    assert good_suffix_table("") == []


def test_matches_naive_on_random_texts():
    # Two-letter alphabet stresses overlaps and periodic patterns,
    # which is where a wrong good-suffix table drops matches.
    rng = random.Random(11)
    alphabet = "AB"
    for _ in range(80):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 30)))
        pattern = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        assert boyer_moore_search(text, pattern) == naive_search(text, pattern)


def test_matches_naive_on_random_words():
    rng = random.Random(23)
    words = ["the", "quick", "brown", "fox", "a", "an", "the"]
    for _ in range(30):
        text = " ".join(rng.choice(words) for _ in range(rng.randint(0, 8)))
        pattern = rng.choice(words + ["zzz", "quick brown"])
        assert boyer_moore_search(text, pattern) == naive_search(text, pattern)


def test_matches_kmp_on_random_texts():
    # The three string searches in this repo must agree everywhere.
    rng = random.Random(31)
    alphabet = "ABC"
    for _ in range(40):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 40)))
        pattern = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        assert boyer_moore_search(text, pattern) == kmp_search(text, pattern)


def test_large_input():
    text = "ab" * 5000  # 10,000 characters
    assert boyer_moore_search(text, "abab") == list(range(0, 9997, 2))
    assert boyer_moore_search(text, "ba") == list(range(1, 9999, 2))
    assert boyer_moore_search(text, "xyz") == []


def test_boyer_moore_contains():
    assert boyer_moore_contains("hello world", "world")
    assert not boyer_moore_contains("hello world", "mars")
    assert boyer_moore_contains("abc", "")
