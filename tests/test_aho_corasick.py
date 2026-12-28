"""Tests for dsa/aho_corasick.py.

Hand-checked cases (the classic he/she/his/hers example, suffix
patterns, overlaps) plus cross-checks against a naive per-pattern
scan on random small-alphabet texts, where matches -- the interesting
case -- are everywhere.
"""

import random

import pytest

from dsa.aho_corasick import AhoCorasick, find_all


def naive_search(text, patterns):
    """Every occurrence, ordered by end position, longest first."""
    results = []
    for pattern in dict.fromkeys(patterns):
        start = text.find(pattern)
        while start != -1:
            results.append((start, pattern))
            start = text.find(pattern, start + 1)
    return sorted(results, key=lambda hit: (hit[0] + len(hit[1]), -len(hit[1])))


def test_classic_example():
    ac = AhoCorasick(["he", "she", "his", "hers"])
    assert ac.search("ushers") == [(1, "she"), (2, "he"), (2, "hers")]


def test_suffix_patterns_all_reported():
    # "a", "ba" and "cba" are suffixes of each other; all end together.
    ac = AhoCorasick(["a", "ba", "cba"])
    assert ac.search("cba") == [(0, "cba"), (1, "ba"), (2, "a")]


def test_overlapping_occurrences():
    ac = AhoCorasick(["a", "aa", "aaa"])
    hits = ac.search("aaaa")
    assert len(hits) == 4 + 3 + 2
    assert ac.count("aaaa") == 9


def test_no_match_and_empty_text():
    ac = AhoCorasick(["xyz", "abc"])
    assert ac.search("nothing here") == []
    assert ac.search("") == []
    assert ac.count("") == 0
    assert not ac.contains_any("nothing here")


def test_empty_pattern_rejected():
    with pytest.raises(ValueError):
        AhoCorasick(["ok", ""])


def test_no_patterns():
    ac = AhoCorasick([])
    assert len(ac) == 0
    assert ac.search("anything") == []
    assert not ac.contains_any("anything")


def test_duplicate_patterns_deduplicated():
    ac = AhoCorasick(["ab", "ab", "b", "ab"])
    assert ac.patterns == ("ab", "b")
    assert len(ac) == 2
    assert "ab" in ac and "ba" not in ac
    assert ac.search("ab") == [(0, "ab"), (1, "b")]


def test_case_sensitive():
    ac = AhoCorasick(["He"])
    assert ac.search("he He hE") == [(3, "He")]


def test_unicode_patterns():
    ac = AhoCorasick(["اردو", "دو"])
    assert ac.search("اردو") == [(0, "اردو"), (2, "دو")]


def test_failure_link_resume():
    # After "abx" fails to extend "abc", the scan must fall back and
    # still catch "bc" ending at the same character.
    ac = AhoCorasick(["abc", "bc", "xbc"])
    assert ac.search("abxbc") == [(2, "xbc"), (3, "bc")]


def test_contains_any_and_count_agree():
    ac = AhoCorasick(["needle", "hay"])
    assert ac.contains_any("a haystack with a needle")
    assert ac.count("hay hay needle") == 3


def test_find_all_helper():
    assert find_all("banana", ["ana", "na"]) == [
        (1, "ana"), (2, "na"), (3, "ana"), (4, "na"),
    ]


def test_cross_check_against_naive_scan():
    rng = random.Random(20261228)
    for _ in range(150):
        alphabet = "abc"[: rng.randint(2, 3)]
        patterns = [
            "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 4)))
            for _ in range(rng.randint(1, 6))
        ]
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 40)))
        ac = AhoCorasick(patterns)
        expected = naive_search(text, patterns)
        assert ac.search(text) == expected
        assert ac.count(text) == len(expected)
        assert ac.contains_any(text) == bool(expected)


def test_large_text_many_patterns():
    rng = random.Random(7)
    patterns = ["".join(rng.choice("abcd") for _ in range(6)) for _ in range(200)]
    text = "".join(rng.choice("abcd") for _ in range(100_000))
    ac = AhoCorasick(patterns)
    assert ac.search(text) == naive_search(text, patterns)
