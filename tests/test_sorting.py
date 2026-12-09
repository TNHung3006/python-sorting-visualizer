"""
Mô-đun kiểm thử tự động (Unit Tests) cho các thuật toán sắp xếp và quản lý dữ liệu.
"""

import unittest
from data_manager import DataManager
from sorting_algorithms import bubble_sort, selection_sort, insertion_sort


class SortingAlgorithmsTest(unittest.TestCase):
    def setUp(self):
        self.dm = DataManager()

    def _run_generator(self, algo_func, data: list[int]):
        arr = list(data)
        last_step = None
        for step in algo_func(arr):
            last_step = step
        return last_step

    def test_generate_random_array(self):
        arr = self.dm.generate_random_array(20)
        self.assertEqual(len(arr), 20)

    def test_generate_random_array_bounds(self):
        with self.assertRaises(ValueError):
            self.dm.generate_random_array(4)
        with self.assertRaises(ValueError):
            self.dm.generate_random_array(101)

    def test_parse_manual_input(self):
        arr = self.dm.parse_manual_input("40, 10, 30, 20, 50")
        self.assertEqual(arr, [40, 10, 30, 20, 50])

    def test_bubble_sort(self):
        arr, colors, comparisons, swaps = self._run_generator(
            bubble_sort, [45, 12, 89, 33, 10, 25]
        )
        self.assertEqual(arr, [10, 12, 25, 33, 45, 89])
        self.assertEqual(len(colors), 6)
        self.assertGreater(comparisons, 0)
        self.assertGreater(swaps, 0)

    def test_bubble_sort_already_sorted(self):
        arr, _, comparisons, swaps = self._run_generator(
            bubble_sort, [5, 10, 15, 20, 25]
        )
        self.assertEqual(arr, [5, 10, 15, 20, 25])
        self.assertEqual(comparisons, 4)
        self.assertEqual(swaps, 0)

    def test_selection_sort(self):
        arr, colors, comparisons, swaps = self._run_generator(
            selection_sort, [45, 12, 89, 33, 10, 25]
        )
        self.assertEqual(arr, [10, 12, 25, 33, 45, 89])
        self.assertEqual(len(colors), 6)
        self.assertEqual(comparisons, 15)  # n*(n-1)/2 = 6*5/2 = 15
        self.assertLessEqual(swaps, 5)     # Selection Sort tối đa n - 1 hoán đổi

    def test_insertion_sort(self):
        arr, colors, comparisons, swaps = self._run_generator(
            insertion_sort, [45, 12, 89, 33, 10, 25]
        )
        self.assertEqual(arr, [10, 12, 25, 33, 45, 89])
        self.assertEqual(len(colors), 6)
        self.assertGreater(comparisons, 0)
        self.assertGreater(swaps, 0)

    def test_insertion_sort_already_sorted(self):
        arr, _, comparisons, swaps = self._run_generator(
            insertion_sort, [5, 10, 15, 20, 25]
        )
        self.assertEqual(arr, [5, 10, 15, 20, 25])
        self.assertEqual(comparisons, 4)
        self.assertEqual(swaps, 0)

    def test_all_algorithms_duplicates_and_reversed(self):
        test_cases = [
            [50, 40, 30, 20, 10],
            [20, 10, 20, 5, 10, 30, 5],
        ]
        for algo in (bubble_sort, selection_sort, insertion_sort):
            for case in test_cases:
                arr, colors, comparisons, swaps = self._run_generator(algo, case)
                self.assertEqual(arr, sorted(case))
                self.assertEqual(len(colors), len(case))
                self.assertGreater(comparisons, 0)
                self.assertGreater(swaps, 0)


if __name__ == "__main__":
    unittest.main()
