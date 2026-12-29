# Binary Search — Two Interview Variants

Date: 2026-12-28

## Problem 1: First and last position of a target

Given a sorted list, find the first and last index of `target`
(`(-1, -1)` if absent), in O(log n).

Plain binary search stops at the first hit, which may be in the middle
of a run of duplicates. Instead, record the hit and keep going:
move `hi` left to hunt for an earlier occurrence, or `lo` right for a
later one. Scanning neighbours from a hit looks simpler but is O(n)
when the whole array equals the target — the exact case interviewers
test.

## Problem 2: Search in a rotated sorted array

`[4, 5, 6, 7, 0, 1, 2]` was sorted, then rotated. It is not fully
sorted, but whichever side of `mid` you look at, **at least one half
is sorted**. Check if `target` falls inside that sorted half's value
range: if yes, search there; if no, it must be in the other half.
Still O(log n), O(1) extra space.

## Key ideas to remember

- Invariant: the answer, if it exists, is always inside `[lo, hi]`.
  Every step must preserve that while shrinking the window.
- `mid = lo + (hi - lo) // 2` avoids integer overflow in languages
  with fixed-width ints (a real historical bug in Java's library).
- Off-by-one errors live in the boundary updates: `lo = mid + 1` /
  `hi = mid - 1`, never `lo = mid`, or the loop may not shrink.

## Tests

`test_binary_search.py` checks the examples plus 500 random inputs
per problem against a brute-force scan:

```bash
python3 -m unittest test_binary_search -v
```
