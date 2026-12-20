"""Trie (prefix tree): word lookup by shared prefixes in O(word length).

Classic ARIN-1108 data-structure problem: store a dictionary so we can
ask not just "is this word in there?" -- a hash set does that -- but
"which words start with this prefix?", the question behind
autocomplete, spell-checkers, and IP routing tables. Scanning every
word costs O(dictionary size) per query; a trie shares the common
prefix of words like "car", "card", and "care" in one path, so both
lookup and prefix queries cost O(length of the word/prefix) plus the
size of the answer.

Each node holds a dict of children keyed by character, a flag for
"a word ends here", and a count of how many stored words live in its
subtree. The count is what makes ``count_words_with_prefix`` O(prefix
length) instead of a walk over every match, and it is also what lets
``delete`` prune safely: a node is only unlinked once its subtree
count drops to zero, so deleting "car" never disturbs "card".

The empty string is a valid word (stored at the root), and the empty
prefix matches every word. Words are case-sensitive and any Unicode
string works -- children are keyed by character, not by a fixed
alphabet array, so memory stays proportional to the total number of
distinct prefixes actually stored.
"""

from typing import Dict, Iterable, Iterator, List, Optional


class _Node:
    __slots__ = ("children", "is_word", "subtree_words")

    def __init__(self) -> None:
        self.children: Dict[str, "_Node"] = {}
        self.is_word = False
        # Number of stored words in this subtree, including a word
        # ending at this node itself.
        self.subtree_words = 0


class Trie:
    """A set of strings with fast prefix queries.

    >>> trie = Trie(["car", "card", "care", "dog"])
    >>> "car" in trie
    True
    >>> "ca" in trie
    False
    >>> trie.starts_with("ca")
    True
    >>> trie.count_words_with_prefix("car")
    3
    >>> trie.words_with_prefix("car")
    ['car', 'card', 'care']
    >>> trie.delete("car")
    True
    >>> trie.words_with_prefix("car")
    ['card', 'care']
    """

    def __init__(self, words: Iterable[str] = ()) -> None:
        self._root = _Node()
        self._size = 0
        for word in words:
            self.insert(word)

    def __len__(self) -> int:
        return self._size

    def __contains__(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_word

    def __iter__(self) -> Iterator[str]:
        """Yield every stored word in sorted order."""
        yield from self.words_with_prefix("")

    def __repr__(self) -> str:
        return f"Trie({self.words_with_prefix('')!r})"

    # -- updates -----------------------------------------------------

    def insert(self, word: str) -> bool:
        """Add ``word``; return True if it was not already present.

        O(len(word)). Duplicate inserts change nothing, so the subtree
        counts never drift.
        """
        self._check(word)
        path = [self._root]
        node = self._root
        for char in word:
            node = node.children.setdefault(char, _Node())
            path.append(node)
        if node.is_word:
            return False
        node.is_word = True
        self._size += 1
        for visited in path:
            visited.subtree_words += 1
        return True

    def delete(self, word: str) -> bool:
        """Remove ``word``; return True if it was present.

        O(len(word)). Nodes left with an empty subtree are unlinked,
        so memory is returned and stale prefixes stop matching.
        """
        self._check(word)
        path = [self._root]
        node = self._root
        for char in word:
            child = node.children.get(char)
            if child is None:
                return False
            path.append(child)
            node = child
        if not node.is_word:
            return False
        node.is_word = False
        self._size -= 1
        for visited in path:
            visited.subtree_words -= 1
        # Prune from the leaf up: stop at the first node still shared.
        for depth in range(len(word), 0, -1):
            if path[depth].subtree_words > 0:
                break
            del path[depth - 1].children[word[depth - 1]]
        return True

    # -- queries -----------------------------------------------------

    def starts_with(self, prefix: str) -> bool:
        """True if any stored word starts with ``prefix``. O(len(prefix))."""
        node = self._walk(prefix)
        return node is not None and node.subtree_words > 0

    def count_words_with_prefix(self, prefix: str) -> int:
        """How many stored words start with ``prefix``. O(len(prefix))."""
        node = self._walk(prefix)
        return node.subtree_words if node is not None else 0

    def words_with_prefix(
        self, prefix: str, limit: Optional[int] = None
    ) -> List[str]:
        """Stored words starting with ``prefix``, in sorted order.

        ``limit`` caps how many are returned (the first ones in sorted
        order), which is what an autocomplete dropdown wants. Costs
        O(len(prefix) + answer size).
        """
        if limit is not None and limit < 0:
            raise ValueError("limit must be non-negative")
        node = self._walk(prefix)
        if node is None or limit == 0:
            return []
        results: List[str] = []
        # Iterative DFS; children pushed in reverse so they pop in
        # sorted order, and a node's own word precedes its extensions.
        stack = [(node, prefix)]
        while stack:
            current, word = stack.pop()
            if current.is_word:
                results.append(word)
                if limit is not None and len(results) >= limit:
                    break
            for char in sorted(current.children, reverse=True):
                stack.append((current.children[char], word + char))
        return results

    def longest_common_prefix(self) -> str:
        """The longest prefix shared by every stored word.

        Empty trie (or a stored empty word) gives ``""``. Walks down
        while there is exactly one child and no word ends on the way.
        """
        if self._size == 0:
            return ""
        chars: List[str] = []
        node = self._root
        while not node.is_word and len(node.children) == 1:
            char, node = next(iter(node.children.items()))
            chars.append(char)
        return "".join(chars)

    # -- internals ---------------------------------------------------

    def _walk(self, text: str) -> Optional[_Node]:
        """Node reached by following ``text``, or None if absent."""
        self._check(text)
        node = self._root
        for char in text:
            child = node.children.get(char)
            if child is None:
                return None
            node = child
        return node

    @staticmethod
    def _check(text: str) -> None:
        if not isinstance(text, str):
            raise TypeError(f"expected str, got {type(text).__name__}")
