import random
import unittest

from binary_search import first_and_last, search_rotated


class TestFirstAndLast(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(first_and_last([5, 7, 7, 8, 8, 10], 8), (3, 4))
        self.assertEqual(first_and_last([5, 7, 7, 8, 8, 10], 6), (-1, -1))
        self.assertEqual(first_and_last([], 1), (-1, -1))
        self.assertEqual(first_and_last([2, 2, 2], 2), (0, 2))
        self.assertEqual(first_and_last([1], 1), (0, 0))

    def test_against_brute_force(self):
        rng = random.Random(42)
        for _ in range(500):
            nums = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 40)))
            target = rng.randint(0, 20)
            hits = [i for i, v in enumerate(nums) if v == target]
            expected = (hits[0], hits[-1]) if hits else (-1, -1)
            self.assertEqual(first_and_last(nums, target), expected)


class TestSearchRotated(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(search_rotated([4, 5, 6, 7, 0, 1, 2], 0), 4)
        self.assertEqual(search_rotated([4, 5, 6, 7, 0, 1, 2], 3), -1)
        self.assertEqual(search_rotated([1], 0), -1)
        self.assertEqual(search_rotated([1, 3], 3), 1)  # not rotated
        self.assertEqual(search_rotated([], 5), -1)

    def test_against_brute_force(self):
        rng = random.Random(7)
        for _ in range(500):
            base = sorted(rng.sample(range(200), rng.randint(0, 40)))
            if base:
                k = rng.randrange(len(base))
                nums = base[k:] + base[:k]
            else:
                nums = []
            target = rng.randint(0, 199)
            expected = nums.index(target) if target in nums else -1
            self.assertEqual(search_rotated(nums, target), expected)


if __name__ == "__main__":
    unittest.main()
