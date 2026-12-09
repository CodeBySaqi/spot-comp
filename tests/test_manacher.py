"""Tests for Manacher's algorithm (dsa/manacher.py)."""

import random
import string

from dsa.manacher import (
    count_palindromic_substrings,
    longest_palindromic_substring,
    manacher_radii,
)


def _naive_longest(s):
    """Brute-force longest palindromic substring (leftmost on ties)."""
    best = ""
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            sub = s[i:j]
            if sub == sub[::-1] and len(sub) > len(best):
                best = sub
    return best


def _naive_count(s):
    """Brute-force count of palindromic substrings."""
    count = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            sub = s[i:j]
            if sub == sub[::-1]:
                count += 1
    return count


def test_empty_string():
    assert longest_palindromic_substring("") == ""
    assert count_palindromic_substrings("") == 0
    assert manacher_radii("") == ([], [])


def test_single_character():
    assert longest_palindromic_substring("x") == "x"
    assert count_palindromic_substrings("x") == 1


def test_classic_odd_example():
    # "babad" has two length-3 answers; the leftmost ("bab") wins.
    assert longest_palindromic_substring("babad") == "bab"


def test_classic_even_example():
    assert longest_palindromic_substring("cbbd") == "bb"


def test_whole_string_palindrome():
    assert longest_palindromic_substring("racecar") == "racecar"
    assert longest_palindromic_substring("abba") == "abba"


def test_no_repeated_characters():
    result = longest_palindromic_substring("abcdef")
    assert len(result) == 1
    assert result in "abcdef"


def test_all_same_characters():
    assert longest_palindromic_substring("aaaa") == "aaaa"
    # 4 singles + 3 doubles + 2 triples + 1 quadruple.
    assert count_palindromic_substrings("aaaa") == 10


def test_hand_checked_radii_odd():
    # Centres: a(1), b(2, "aba"), a(3, "ababa"), b(2), a(1); no evens.
    d1, d2 = manacher_radii("ababa")
    assert d1 == [1, 2, 3, 2, 1]
    assert d2 == [0, 0, 0, 0, 0]


def test_hand_checked_radii_even():
    # Only the centre between the two b's sees anything: "bb", "abba".
    d1, d2 = manacher_radii("abba")
    assert d1 == [1, 1, 1, 1]
    assert d2 == [0, 0, 2, 0]


def test_hand_checked_counts():
    assert count_palindromic_substrings("aaa") == 6
    assert count_palindromic_substrings("ababa") == 9
    assert count_palindromic_substrings("abc") == 3


def test_longest_matches_naive_on_random_texts():
    rng = random.Random(20261209)
    for _ in range(80):
        text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 12)))
        assert longest_palindromic_substring(text) == _naive_longest(text)
    words = ["banana", "civic", "deed", "level", "rotor", "kayak"]
    for _ in range(30):
        text = "".join(rng.choice(words) for _ in range(rng.randint(1, 3)))
        assert longest_palindromic_substring(text) == _naive_longest(text)


def test_count_matches_naive_on_random_texts():
    rng = random.Random(20261209)
    for _ in range(60):
        text = "".join(rng.choice("abc") for _ in range(rng.randint(0, 10)))
        assert count_palindromic_substrings(text) == _naive_count(text)


def test_radii_rebuild_every_palindrome():
    # Every radius must describe a real palindrome, and the longest
    # radius must match the reported longest substring.
    rng = random.Random(20261209)
    for _ in range(40):
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 15)))
        d1, d2 = manacher_radii(text)
        for i, k in enumerate(d1):
            assert text[i - k + 1:i + k] == text[i - k + 1:i + k][::-1]
        for i, k in enumerate(d2):
            if k:
                assert text[i - k:i + k] == text[i - k:i + k][::-1]
        longest = longest_palindromic_substring(text)
        assert longest == longest[::-1]
        assert len(longest) == max(
            max((2 * k - 1 for k in d1), default=0),
            max((2 * k for k in d2), default=0),
        )


def test_large_inputs_stay_fast():
    assert longest_palindromic_substring("a" * 10_000) == "a" * 10_000
    assert count_palindromic_substrings("a" * 1000) == 1000 * 1001 // 2
    rng = random.Random(20261209)
    text = "".join(rng.choice(string.ascii_lowercase) for _ in range(10_000))
    result = longest_palindromic_substring(text)
    assert result == result[::-1]
    assert len(result) >= 1
