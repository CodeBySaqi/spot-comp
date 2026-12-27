"""Tests for dsa/suffix_array.py.

Hand-checked cases (banana, mississippi) plus cross-checks against
naive suffix sorting / substring enumeration on random small-alphabet
texts, where repeats -- the interesting case -- are everywhere.
"""

import random
import string

from dsa.suffix_array import SuffixIndex, build_lcp, build_suffix_array


def naive_sa(s):
    return sorted(range(len(s)), key=lambda i: s[i:])


def naive_lcp(s, sa):
    out = [0] * len(s)
    for pos in range(1, len(s)):
        a, b = sa[pos], sa[pos - 1]
        h = 0
        while a + h < len(s) and b + h < len(s) and s[a + h] == s[b + h]:
            h += 1
        out[pos] = h
    return out


def naive_find(text, pattern):
    if not pattern:
        return list(range(len(text) + 1))
    return [i for i in range(len(text) - len(pattern) + 1)
            if text.startswith(pattern, i)]


def test_banana():
    assert build_suffix_array("banana") == [5, 3, 1, 0, 4, 2]
    assert build_lcp("banana") == [0, 1, 3, 0, 0, 2]


def test_mississippi():
    s = "mississippi"
    assert build_suffix_array(s) == naive_sa(s)
    assert build_lcp(s) == naive_lcp(s, naive_sa(s))


def test_empty_and_single():
    assert build_suffix_array("") == []
    assert build_lcp("") == []
    assert build_suffix_array("a") == [0]
    assert build_lcp("a") == [0]
    idx = SuffixIndex("")
    assert idx.find("a") == []
    assert idx.longest_repeated_substring() == ""
    assert idx.distinct_substrings() == 0


def test_all_same_char():
    # Suffixes of "aaaa" sort shortest-first; LCPs are 0,1,2,3.
    assert build_suffix_array("aaaa") == [3, 2, 1, 0]
    assert build_lcp("aaaa") == [0, 1, 2, 3]


def test_already_sorted_and_reverse():
    assert build_suffix_array("abcd") == [0, 1, 2, 3]
    assert build_suffix_array("dcba") == [3, 2, 1, 0]


def test_find_overlapping():
    idx = SuffixIndex("banana")
    assert idx.find("ana") == [1, 3]
    assert idx.find("a") == [1, 3, 5]
    assert idx.find("banana") == [0]
    assert idx.find("xyz") == []
    assert idx.find("") == list(range(7))
    assert idx.count("na") == 2


def test_longest_repeated():
    assert SuffixIndex("banana").longest_repeated_substring() == "ana"
    assert SuffixIndex("abcd").longest_repeated_substring() == ""
    assert SuffixIndex("aaaa").longest_repeated_substring() == "aaa"
    assert SuffixIndex("mississippi").longest_repeated_substring() == "issi"


def test_distinct_substrings():
    assert SuffixIndex("banana").distinct_substrings() == 15
    assert SuffixIndex("aaaa").distinct_substrings() == 4
    assert SuffixIndex("abcd").distinct_substrings() == 10


def test_random_against_naive():
    rng = random.Random(20261227)
    for _ in range(120):
        n = rng.randrange(0, 40)
        s = "".join(rng.choice("abc") for _ in range(n))
        sa = build_suffix_array(s)
        assert sa == naive_sa(s), s
        assert build_lcp(s, sa) == naive_lcp(s, sa), s
        idx = SuffixIndex(s)
        # distinct substrings vs brute-force set
        brute = {s[i:j] for i in range(n) for j in range(i + 1, n + 1)}
        assert idx.distinct_substrings() == len(brute), s
        # longest repeated vs brute force (length only: ties may differ)
        repeated = [t for t in brute if s.count(t) >= 2 or
                    len(naive_find(s, t)) >= 2]
        expected_len = max((len(t) for t in repeated), default=0)
        got = idx.longest_repeated_substring()
        assert len(got) == expected_len, s
        assert len(naive_find(s, got)) >= 2 or got == ""


def test_random_find_against_naive():
    rng = random.Random(1108)
    for _ in range(60):
        text = "".join(rng.choice("ab") for _ in range(rng.randrange(0, 60)))
        idx = SuffixIndex(text)
        for _ in range(10):
            m = rng.randrange(0, 6)
            pattern = "".join(rng.choice("abc") for _ in range(m))
            assert idx.find(pattern) == naive_find(text, pattern), (
                text, pattern)
            assert idx.count(pattern) == len(naive_find(text, pattern))


def test_longer_text():
    rng = random.Random(42)
    text = "".join(rng.choice(string.ascii_lowercase) for _ in range(2000))
    idx = SuffixIndex(text)
    assert idx.sa == naive_sa(text)
    for pattern in (text[100:110], text[:5], "zzzzzz", text[-3:]):
        assert idx.find(pattern) == naive_find(text, pattern)


def test_unicode():
    s = "héllo héllo"
    idx = SuffixIndex(s)
    assert idx.sa == naive_sa(s)
    assert idx.find("héllo") == [0, 6]
    assert idx.longest_repeated_substring() == "héllo"
