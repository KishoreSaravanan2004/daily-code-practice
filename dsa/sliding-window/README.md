# Sliding Window: Longest Substring Without Repeating Characters

**Date:** 2026-12-25

## Problem
Given a string, find the length of the longest substring with no repeated
character. `"abcabcbb"` -> `3` (`"abc"`), `"pwwkew"` -> `3` (`"wke"`).

## Key idea
Maintain a window `[left, right]` that always holds unique characters.
Store the last index of every character seen. When the character at
`right` was already seen *inside* the window, jump `left` to just after
that earlier occurrence -- one jump restores uniqueness, instead of
shrinking the window one character at a time.

Two details that are easy to get wrong:

1. **Only jump if the previous occurrence is inside the window**
   (`last_seen[ch] >= left`). In `"abba"`, when the final `a` arrives its
   previous index (0) is already left of the window; jumping would move
   `left` backwards and break the invariant.
2. **Substring, not subsequence.** `"pwwkew"` -> `"pwke"` (length 4) is a
   subsequence; the correct substring answer is 3.

## Complexity
- Time: **O(n)** -- each index enters/leaves the window at most once.
- Space: **O(min(n, alphabet))** for the last-seen map.
- Brute force checking every start position is O(n^2); I kept it in the
  code only as a reference to validate the fast version.

## Verification
`test_longest_unique_substring.py` covers the examples, edge cases
(empty string, single char, all-same, all-unique), and cross-checks the
O(n) solution against brute force on 500 random strings over alphabets of
size 2, 3, 5 and 26. All tests pass.

## What I learned
Sliding window works when shrinking from the left can always fix a broken
window. Remembering *where* I last saw each character turns the shrink
step into a direct jump -- that is what makes it O(n) instead of O(n^2).
