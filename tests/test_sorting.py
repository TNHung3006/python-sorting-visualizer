"""
Mô-đun kiểm thử tổng thể (Unit Tests) cho đầy đủ 5 thuật toán sắp xếp,
quản lý dữ liệu (số thực, số âm, đọc file .txt/.csv) và hàm đo hiệu năng benchmark.
"""

import os
import tempfile
import unittest

from data_manager import DataManager, format_number
from sorting_algorithms import (
    ALGORITHMS,
    bubble_sort,
    selection_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
    benchmark_algorithm,
)


class SortingAlgorithmsTest(unittest.TestCase):
    def setUp(self):
        self.dm = DataManager()

    def _run_generator(self, algo_func, data: list[float]):
        arr = list(data)
        last_step = None
        for step in algo_func(arr):
            last_step = step
        return last_step

    def test_generate_array_modes_and_bounds(self):
        for mode in ("Ngẫu nhiên", "Gần sắp xếp", "Đảo ngược"):
            arr = self.dm.generate_array(20, mode=mode)
            self.assertEqual(len(arr), 20)

        arr_rev = self.dm.generate_array(15, mode="Đảo ngược")
        self.assertEqual(arr_rev, sorted(arr_rev, reverse=True))

        with self.assertRaises(ValueError):
            self.dm.generate_random_array(4)
        with self.assertRaises(ValueError):
            self.dm.generate_random_array(101)

    def test_parse_manual_input_float_and_negative(self):
        arr = self.dm.parse_manual_input("12.5, -8, 0, 34.25, -15.5, 7")
        self.assertEqual(arr, [12.5, -8.0, 0.0, 34.25, -15.5, 7.0])
        self.assertEqual(format_number(12.0), "12")
        self.assertEqual(format_number(-3.5), "-3.5")

        with self.assertRaises(ValueError):
            self.dm.parse_manual_input("1, 2, abc, 4, 5")

    def test_load_from_file_txt_and_csv(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        arr_txt_path = os.path.join(base_dir, "sample_data", "sample_array.txt")
        txt_path = os.path.join(base_dir, "sample_data", "sample_float.txt")
        csv_path = os.path.join(base_dir, "sample_data", "sample_float_negative.csv")

        arr_sample = self.dm.load_from_file(arr_txt_path)
        self.assertEqual(len(arr_sample), 15)

        arr_txt = self.dm.load_from_file(txt_path)
        self.assertEqual(len(arr_txt), 15)

        arr_csv = self.dm.load_from_file(csv_path)
        self.assertEqual(len(arr_csv), 15)
        self.assertTrue(any(x < 0 for x in arr_csv))
        self.assertTrue(any(not float(x).is_integer() for x in arr_csv))

        # Kiểm tra bắt lỗi tệp dữ liệu sai định dạng
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
            tmp.write("10, 20, invalid_num, 40, 50")
            tmp_path = tmp.name
        try:
            with self.assertRaises(ValueError):
                self.dm.load_from_file(tmp_path)
        finally:
            os.remove(tmp_path)

    def test_all_five_algorithms_edge_cases(self):
        test_cases = [
            [45, 12, 89, 33, 10, 25],                          # Mảng số nguyên ngẫu nhiên
            [5, 10, 15, 20, 25],                               # Đã sắp xếp
            [50, 40, 30, 20, 10],                              # Đảo ngược hoàn toàn
            [20, 10, 20, 5, 10, 30, 5],                        # Nhiều phần tử trùng lặp
            [-15, 0, -3, 20, -100, 7, 0],                      # Mảng số âm & số 0
            [3.14, -2.5, 0.0, 1.5, -2.5, 10.75, -0.1, 4.2],    # Mảng số thực & số âm
        ]
        for algo_name, algo_func in ALGORITHMS.items():
            for case in test_cases:
                arr_asc, colors, comparisons, swaps, active_line = self._run_generator(algo_func, case)
                self.assertEqual(arr_asc, sorted(case), f"Thất bại Tăng dần ở {algo_name} với {case}")
                self.assertEqual(len(colors), len(case))
                self.assertGreaterEqual(comparisons, 0)
                self.assertGreaterEqual(swaps, 0)
                self.assertIsInstance(active_line, int)

                # Kiểm thử chiều Giảm dần (descending=True)
                arr_desc = list(case)
                last_desc = None
                for step in algo_func(arr_desc, descending=True):
                    last_desc = step
                self.assertEqual(last_desc[0], sorted(case, reverse=True), f"Thất bại Giảm dần ở {algo_name}")

    def test_bubble_and_insertion_best_case_counters(self):
        sorted_arr = [5, 10, 15, 20, 25]
        _, _, b_cmp, b_swp, _ = self._run_generator(bubble_sort, sorted_arr)
        self.assertEqual(b_cmp, 4)
        self.assertEqual(b_swp, 0)

        _, _, i_cmp, i_swp, _ = self._run_generator(insertion_sort, sorted_arr)
        self.assertEqual(i_cmp, 4)
        self.assertEqual(i_swp, 0)

    def test_selection_sort_exact_comparisons(self):
        _, _, s_cmp, s_swp, _ = self._run_generator(selection_sort, [45, 12, 89, 33, 10, 25])
        self.assertEqual(s_cmp, 15)  # n*(n-1)/2 = 6*5/2 = 15
        self.assertLessEqual(s_swp, 5)

    def test_merge_and_quick_sort_specific(self):
        data = [12.5, -8, 34.2, 0, -15.5, 22, 9.8, -3.4]
        for algo in (merge_sort, quick_sort):
            arr, _, comparisons, swaps, _ = self._run_generator(algo, data)
            self.assertEqual(arr, sorted(data))
            self.assertGreater(comparisons, 0)
            self.assertGreater(swaps, 0)

    def test_benchmark_algorithm_fair_deepcopy(self):
        original = [30, 10, -5.5, 20, 0, 15.2, -10]
        snapshot = list(original)
        for algo_name, algo_func in ALGORITHMS.items():
            for descending in (False, True):
                result = benchmark_algorithm(algo_name, original, descending=descending)
                self.assertEqual(original, snapshot)  # Không làm biến đổi mảng gốc
                self.assertEqual(result["sorted_array"], sorted(original, reverse=descending))
                self.assertGreaterEqual(result["time_ms"], 0.0)
                self.assertGreater(result["comparisons"], 0)

                # Đảm bảo bộ đếm thuần khớp tuyệt đối với bộ đếm của Generator mô phỏng
                gen_arr = list(original)
                last_step = None
                for step in algo_func(gen_arr, descending=descending):
                    last_step = step
                self.assertEqual(result["comparisons"], last_step[2])
                self.assertEqual(result["swaps"], last_step[3])


if __name__ == "__main__":
    unittest.main()
