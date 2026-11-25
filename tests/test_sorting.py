"""
Mô-đun kiểm thử tự động (Unit Tests) cho các thuật toán sắp xếp và quản lý dữ liệu.
"""

import unittest
from data_manager import DataManager
from sorting_algorithms import bubble_sort


class BubbleSortTest(unittest.TestCase):
    def setUp(self):
        self.dm = DataManager()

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
        arr = [45, 12, 89, 33, 10, 25]
        gen = bubble_sort(arr)
        last_arr, last_colors = None, None
        for step_arr, step_colors in gen:
            last_arr, last_colors = step_arr, step_colors

        self.assertEqual(last_arr, [10, 12, 25, 33, 45, 89])
        self.assertEqual(len(last_colors), 6)


if __name__ == "__main__":
    unittest.main()
