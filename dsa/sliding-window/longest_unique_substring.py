"""
Longest substring without repeating characters.

Problem
-------
Given a string, return the length of the longest substring that contains
no repeated character, along with one such substring.

Example:
    "abcabcbb" -> (3, "abc")
    "bbbbb"    -> (1, "b")
    "pwwkew"   -> (3, "wke")   # note: "pwke" is a subsequence, not substring

Approach (sliding window)
-------------------------
Keep a window [left, right] that always contains unique characters.
Move `right` one step at a time. Remember the last index where each
character was seen. If the current character was already seen inside the
current window, jump `left` to just after that previous occurrence --
this shrinks the window back to unique characters in one move instead of
shrinking it character by character.

Why the jump is safe: any valid window ending at `right` cannot include
the earlier copy of the repeated character, so `left` must move past it.
Nothing between the old `left` and that point can help either, because
every window starting there would still contain both copies.

Complexity
----------
Time:  O(n) -- each index enters and leaves the window at most once.
Space: O(min(n, alphabet)) -- one entry per distinct character seen.
"""


def longest_unique_substring(s: str) -> tuple[int, str]:
    """Return (length, substring) of the longest repeat-free substring."""
    last_seen: dict[str, int] = {}
    left = 0
    best_len = 0
    best_start = 0

    for right, ch in enumerate(s):
        # If ch already appears inside the current window, move the left
        # edge past its previous occurrence.
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right

        window_len = right - left + 1
        if window_len > best_len:
            best_len = window_len
            best_start = left

    return best_len, s[best_start:best_start + best_len]


def brute_force(s: str) -> int:
    """O(n^2) reference used only to cross-check the fast version in tests."""
    best = 0
    for i in range(len(s)):
        seen = set()
        for j in range(i, len(s)):
            if s[j] in seen:
                break
            seen.add(s[j])
            best = max(best, j - i + 1)
    return best


if __name__ == "__main__":
    for text in ["abcabcbb", "bbbbb", "pwwkew", "", "au", "dvdf"]:
        length, sub = longest_unique_substring(text)
        print(f"{text!r:12} -> length={length}, substring={sub!r}")
