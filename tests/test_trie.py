"""Tests for dsa.trie."""

import random
import string

import pytest

from dsa.trie import Trie


def test_empty_trie():
    trie = Trie()
    assert len(trie) == 0
    assert "" not in trie
    assert not trie.starts_with("")
    assert not trie.starts_with("a")
    assert trie.count_words_with_prefix("") == 0
    assert trie.words_with_prefix("") == []
    assert list(trie) == []
    assert trie.longest_common_prefix() == ""
    assert trie.delete("anything") is False


def test_single_word():
    trie = Trie()
    assert trie.insert("hello") is True
    assert len(trie) == 1
    assert "hello" in trie
    assert "hell" not in trie  # a prefix is not a word
    assert "helloo" not in trie
    assert trie.starts_with("hell")
    assert trie.starts_with("hello")
    assert not trie.starts_with("helloo")
    assert not trie.starts_with("x")


def test_duplicate_insert_changes_nothing():
    trie = Trie(["car", "card"])
    assert trie.insert("car") is False
    assert len(trie) == 2
    assert trie.count_words_with_prefix("car") == 2
    assert trie.count_words_with_prefix("") == 2


def test_shared_prefixes_hand_checked():
    trie = Trie(["car", "card", "care", "careful", "dog", "do"])
    assert len(trie) == 6
    assert trie.count_words_with_prefix("car") == 4
    assert trie.count_words_with_prefix("care") == 2
    assert trie.count_words_with_prefix("do") == 2
    assert trie.count_words_with_prefix("x") == 0
    assert trie.words_with_prefix("car") == ["car", "card", "care", "careful"]
    assert trie.words_with_prefix("care") == ["care", "careful"]
    assert trie.words_with_prefix("dog") == ["dog"]
    assert trie.words_with_prefix("z") == []


def test_iteration_is_sorted():
    trie = Trie(["banana", "apple", "app", "apricot", "berry"])
    assert list(trie) == ["app", "apple", "apricot", "banana", "berry"]


def test_words_with_prefix_limit():
    trie = Trie(["car", "card", "care", "careful", "cart"])
    assert trie.words_with_prefix("car", limit=2) == ["car", "card"]
    assert trie.words_with_prefix("car", limit=0) == []
    assert trie.words_with_prefix("car", limit=99) == trie.words_with_prefix("car")
    with pytest.raises(ValueError):
        trie.words_with_prefix("car", limit=-1)


def test_empty_string_is_a_valid_word():
    trie = Trie(["", "a", "ab"])
    assert "" in trie
    assert len(trie) == 3
    assert trie.count_words_with_prefix("") == 3
    assert list(trie) == ["", "a", "ab"]
    assert trie.longest_common_prefix() == ""
    assert trie.delete("") is True
    assert "" not in trie
    assert list(trie) == ["a", "ab"]


def test_delete_word_keeps_longer_words():
    trie = Trie(["car", "card", "care"])
    assert trie.delete("car") is True
    assert "car" not in trie
    assert trie.starts_with("car")  # card/care still pass through here
    assert trie.words_with_prefix("car") == ["card", "care"]
    assert len(trie) == 2
    assert trie.delete("car") is False  # already gone


def test_delete_prunes_dead_branches():
    trie = Trie(["car", "dog"])
    assert trie.delete("dog") is True
    assert not trie.starts_with("d")
    assert trie.count_words_with_prefix("d") == 0
    assert list(trie) == ["car"]
    # Re-inserting after pruning rebuilds the branch cleanly.
    assert trie.insert("door") is True
    assert trie.words_with_prefix("do") == ["door"]


def test_delete_missing_and_prefix_only():
    trie = Trie(["card"])
    assert trie.delete("car") is False  # prefix, not a word
    assert trie.delete("cards") is False
    assert trie.delete("x") is False
    assert list(trie) == ["card"]


def test_longest_common_prefix():
    assert Trie(["flower", "flow", "flight"]).longest_common_prefix() == "fl"
    assert Trie(["dog", "racecar", "car"]).longest_common_prefix() == ""
    assert Trie(["alone"]).longest_common_prefix() == "alone"
    assert Trie(["car", "card"]).longest_common_prefix() == "car"
    assert Trie(["ab", "a"]).longest_common_prefix() == "a"


def test_case_sensitive_and_unicode():
    trie = Trie(["Apple", "apple", "café", "cafè", "اردو"])
    assert "Apple" in trie and "apple" in trie
    assert "APPLE" not in trie
    assert trie.words_with_prefix("caf") == ["cafè", "café"]
    assert trie.words_with_prefix("ار") == ["اردو"]


def test_non_string_rejected():
    trie = Trie(["a"])
    for bad in (1, None, b"a", ["a"]):
        with pytest.raises(TypeError):
            trie.insert(bad)
        with pytest.raises(TypeError):
            trie.delete(bad)
        with pytest.raises(TypeError):
            trie.starts_with(bad)


def test_constructor_deduplicates():
    trie = Trie(["a", "a", "ab", "ab", "ab"])
    assert len(trie) == 2
    assert trie.count_words_with_prefix("a") == 2


def test_random_operations_cross_checked_against_set():
    rng = random.Random(20261220)
    alphabet = "abc"  # tiny alphabet -> many shared prefixes
    pool = [
        "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 6)))
        for _ in range(120)
    ]
    trie = Trie()
    reference = set()
    for _ in range(600):
        word = rng.choice(pool)
        if rng.random() < 0.55:
            assert trie.insert(word) == (word not in reference)
            reference.add(word)
        else:
            assert trie.delete(word) == (word in reference)
            reference.discard(word)
        assert len(trie) == len(reference)
        assert (word in trie) == (word in reference)
    assert list(trie) == sorted(reference)
    for _ in range(200):
        prefix = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 4)))
        expected = sorted(w for w in reference if w.startswith(prefix))
        assert trie.words_with_prefix(prefix) == expected
        assert trie.count_words_with_prefix(prefix) == len(expected)
        assert trie.starts_with(prefix) == bool(expected)


def test_large_dictionary():
    rng = random.Random(7)
    words = {
        "".join(rng.choices(string.ascii_lowercase, k=rng.randint(3, 10)))
        for _ in range(5000)
    }
    trie = Trie(words)
    assert len(trie) == len(words)
    assert list(trie) == sorted(words)
    for prefix in ("a", "ab", "z", "qzx"):
        expected = sorted(w for w in words if w.startswith(prefix))
        assert trie.words_with_prefix(prefix) == expected
        assert trie.count_words_with_prefix(prefix) == len(expected)
