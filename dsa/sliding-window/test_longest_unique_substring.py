"""Tests for longest_unique_substring. Run: python3 -m pytest -q
(or simply: python3 test_longest_unique_substring.py)"""

import random
import string

from longest_unique_substring import brute_force, longest_unique_substring


def check(s, expected_len):
    length, sub = longest_unique_substring(s)
    assert length == expected_len, (s, length, expected_len)
    assert len(sub) == length
    assert len(set(sub)) == len(sub), "substring must have unique chars"
    assert sub in s, "result must be a substring of the input"


def test_examples():
    check("abcabcbb", 3)
    check("bbbbb", 1)
    check("pwwkew", 3)
    check("dvdf", 3)      # "vdf" -- left must jump past first 'd'
    check("abba", 2)      # repeat outside window must not move left back
    check("tmmzuxt", 5)   # "mzuxt"


def test_edge_cases():
    check("", 0)
    check("a", 1)
    check("au", 2)
    check("abcdef", 6)    # whole string already unique
    check("aaaaaa", 1)


def test_against_brute_force():
    rng = random.Random(42)
    for _ in range(500):
        alphabet = string.ascii_lowercase[: rng.choice([2, 3, 5, 26])]
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 40)))
        length, _ = longest_unique_substring(s)
        assert length == brute_force(s), s


if __name__ == "__main__":
    test_examples()
    test_edge_cases()
    test_against_brute_force()
    print("All tests passed.")
