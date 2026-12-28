"""Aho-Corasick multi-pattern string search.

KMP finds one pattern in O(n + m).  Aho-Corasick generalises it to a
whole dictionary of patterns at once: build a trie of the patterns,
add "failure links" (the KMP idea lifted to a tree -- from each node,
where to resume when the next character does not extend any pattern),
then scan the text once.  Every pattern ending at each position is
reported, including patterns that are suffixes of other patterns and
overlapping occurrences.

Build is O(total pattern length); scanning is O(n + matches), no
matter how many patterns there are.  That is why the algorithm sits
inside grep-like tools, intrusion detection and bioinformatics
scanners that watch for thousands of signatures in one pass.
"""

from collections import deque


class AhoCorasick:
    """Search a text for many patterns in a single pass.

    >>> ac = AhoCorasick(["he", "she", "his", "hers"])
    >>> ac.search("ushers")
    [(1, 'she'), (2, 'he'), (2, 'hers')]
    """

    def __init__(self, patterns):
        # Deduplicate while keeping the caller's order; an empty pattern
        # would match at every position, which is never what is wanted.
        seen = set()
        unique = []
        for pattern in patterns:
            if not pattern:
                raise ValueError("patterns must not be empty")
            if pattern not in seen:
                seen.add(pattern)
                unique.append(pattern)
        self._patterns = tuple(unique)

        # Trie nodes as parallel lists: transitions, failure link, and
        # the pattern indices that end at (or via failure links from)
        # each node.
        self._next = [{}]      # node -> {char: node}
        self._fail = [0]
        self._out = [[]]       # node -> [pattern index, ...]
        for index, pattern in enumerate(self._patterns):
            node = 0
            for char in pattern:
                nxt = self._next[node].get(char)
                if nxt is None:
                    nxt = len(self._next)
                    self._next[node][char] = nxt
                    self._next.append({})
                    self._fail.append(0)
                    self._out.append([])
                node = nxt
            self._out[node].append(index)
        self._build_failure_links()

    def _build_failure_links(self):
        """Breadth-first: a node's failure link points at the longest
        proper suffix of the node's string that is also a trie prefix.
        Output lists are merged along the way, so scanning never has to
        chase failure links just to report suffix patterns."""
        queue = deque()
        for child in self._next[0].values():
            self._fail[child] = 0
            queue.append(child)
        while queue:
            node = queue.popleft()
            for char, child in self._next[node].items():
                fallback = self._fail[node]
                while fallback and char not in self._next[fallback]:
                    fallback = self._fail[fallback]
                self._fail[child] = self._next[fallback].get(char, 0)
                # Patterns ending at the failure target also end here.
                self._out[child].extend(self._out[self._fail[child]])
                queue.append(child)

    @property
    def patterns(self):
        """The deduplicated patterns, in the order they were given."""
        return self._patterns

    def __len__(self):
        return len(self._patterns)

    def __contains__(self, pattern):
        return pattern in self._patterns

    def search(self, text):
        """Every occurrence as (start_index, pattern) pairs.

        Ordered by end position; patterns ending at the same position
        are reported longest first (they start earliest).  Overlapping
        occurrences and patterns that are suffixes of other patterns
        are all included.
        """
        results = []
        node = 0
        for pos, char in enumerate(text):
            while node and char not in self._next[node]:
                node = self._fail[node]
            node = self._next[node].get(char, 0)
            for index in self._out[node]:
                pattern = self._patterns[index]
                results.append((pos - len(pattern) + 1, pattern))
        return results

    def count(self, text):
        """Number of (possibly overlapping) occurrences in ``text``."""
        total = 0
        node = 0
        for char in text:
            while node and char not in self._next[node]:
                node = self._fail[node]
            node = self._next[node].get(char, 0)
            total += len(self._out[node])
        return total

    def contains_any(self, text):
        """True as soon as any pattern occurs in ``text``."""
        node = 0
        for char in text:
            while node and char not in self._next[node]:
                node = self._fail[node]
            node = self._next[node].get(char, 0)
            if self._out[node]:
                return True
        return False


def find_all(text, patterns):
    """One-shot helper: build an automaton and search ``text``."""
    return AhoCorasick(patterns).search(text)
