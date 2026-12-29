"""Binary search practice: first/last position and rotated-array search.

Two classic interview variants built on the same idea -- keep a [lo, hi]
window that must contain the answer, check the middle, and throw away
the half that cannot contain it. Each step halves the window, so both
run in O(log n) time and O(1) extra space.
"""


def first_and_last(nums: list[int], target: int) -> tuple[int, int]:
    """Return (first_index, last_index) of target in a sorted list.

    Returns (-1, -1) when target is absent. Plain binary search finds
    *some* occurrence; to pin down the edges we keep searching after a
    hit: for the first index we move hi left, for the last we move lo
    right. That keeps O(log n) instead of scanning neighbours, which
    would degrade to O(n) when every element equals target.
    """
    first = _edge(nums, target, find_first=True)
    if first == -1:
        return (-1, -1)
    last = _edge(nums, target, find_first=False)
    return (first, last)


def _edge(nums: list[int], target: int, find_first: bool) -> int:
    lo, hi, answer = 0, len(nums) - 1, -1
    while lo <= hi:
        mid = lo + (hi - lo) // 2  # avoids overflow in fixed-width ints
        if nums[mid] == target:
            answer = mid
            if find_first:
                hi = mid - 1  # an earlier occurrence may still exist
            else:
                lo = mid + 1  # a later occurrence may still exist
        elif nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return answer


def search_rotated(nums: list[int], target: int) -> int:
    """Search a rotated sorted list of distinct values; -1 if absent.

    Example: [4, 5, 6, 7, 0, 1, 2] is [0..7] rotated. The list is not
    fully sorted, but at any mid, at least one half *is* sorted.
    Check whether target lies inside that sorted half's value range;
    if yes search there, otherwise search the other half.
    """
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:
            # Left half [lo..mid] is sorted.
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            # Right half [mid..hi] is sorted.
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


if __name__ == "__main__":
    print(first_and_last([5, 7, 7, 8, 8, 10], 8))   # (3, 4)
    print(first_and_last([5, 7, 7, 8, 8, 10], 6))   # (-1, -1)
    print(search_rotated([4, 5, 6, 7, 0, 1, 2], 0))  # 4
    print(search_rotated([4, 5, 6, 7, 0, 1, 2], 3))  # -1
