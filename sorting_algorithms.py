"""
Mô-đun cài đặt đầy đủ 5 thuật toán sắp xếp sử dụng cơ chế hàm sinh Generator (yield / yield from).
Hỗ trợ cả 2 chiều sắp xếp: Tăng dần (descending=False) và Giảm dần (descending=True).
Mỗi bước yield trả về bộ 5 giá trị:
    (mảng_hiện_tại, danh_sách_màu, số_lần_so_sánh, số_lần_hoán_đổi_gán, chỉ_số_dòng_code)
"""

import copy
import time

from config import (
    COLOR_DEFAULT,
    COLOR_COMPARING,
    COLOR_SWAPPING,
    COLOR_MIN,
    COLOR_KEY,
    COLOR_LEFT_HALF,
    COLOR_RIGHT_HALF,
    COLOR_PIVOT,
    COLOR_SORTED,
)


def bubble_sort(arr: list[float], descending: bool = False):
    """Hàm sinh (Generator) mô phỏng thuật toán Bubble Sort (Tăng dần / Giảm dần)."""
    n = len(arr)
    comparisons = 0
    swaps = 0

    for i in range(n - 1):
        swapped = False

        for j in range(n - 1 - i):
            comparisons += 1

            colors = [
                COLOR_SORTED if idx >= n - i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[j] = COLOR_COMPARING
            colors[j + 1] = COLOR_COMPARING
            yield arr, colors, comparisons, swaps, 4

            need_swap = (arr[j] < arr[j + 1]) if descending else (arr[j] > arr[j + 1])
            if need_swap:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True

                colors = [
                    COLOR_SORTED if idx >= n - i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[j] = COLOR_SWAPPING
                colors[j + 1] = COLOR_SWAPPING
                yield arr, colors, comparisons, swaps, 5

        if not swapped:
            colors = [COLOR_SORTED for _ in range(n)]
            yield arr, colors, comparisons, swaps, 7
            return

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, comparisons, swaps, 8


def selection_sort(arr: list[float], descending: bool = False):
    """Hàm sinh (Generator) mô phỏng thuật toán Selection Sort (Tăng dần / Giảm dần)."""
    n = len(arr)
    comparisons = 0
    swaps = 0

    for i in range(n - 1):
        best_idx = i

        colors = [
            COLOR_SORTED if idx < i else COLOR_DEFAULT
            for idx in range(n)
        ]
        colors[best_idx] = COLOR_MIN
        yield arr, colors, comparisons, swaps, 2

        for j in range(i + 1, n):
            comparisons += 1

            colors = [
                COLOR_SORTED if idx < i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[best_idx] = COLOR_MIN
            colors[j] = COLOR_COMPARING
            yield arr, colors, comparisons, swaps, 4

            is_better = (arr[j] > arr[best_idx]) if descending else (arr[j] < arr[best_idx])
            if is_better:
                best_idx = j
                colors = [
                    COLOR_SORTED if idx < i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[best_idx] = COLOR_MIN
                yield arr, colors, comparisons, swaps, 5

        if best_idx != i:
            arr[i], arr[best_idx] = arr[best_idx], arr[i]
            swaps += 1

            colors = [
                COLOR_SORTED if idx < i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[i] = COLOR_SWAPPING
            colors[best_idx] = COLOR_SWAPPING
            yield arr, colors, comparisons, swaps, 7

        colors = [
            COLOR_SORTED if idx <= i else COLOR_DEFAULT
            for idx in range(n)
        ]
        yield arr, colors, comparisons, swaps, 1

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, comparisons, swaps, 8


def insertion_sort(arr: list[float], descending: bool = False):
    """Hàm sinh (Generator) mô phỏng thuật toán Insertion Sort (Tăng dần / Giảm dần)."""
    n = len(arr)
    comparisons = 0
    swaps = 0

    for i in range(1, n):
        key = arr[i]
        j = i - 1

        colors = [
            COLOR_SORTED if idx < i else COLOR_DEFAULT
            for idx in range(n)
        ]
        colors[i] = COLOR_KEY
        yield arr, colors, comparisons, swaps, 2

        while j >= 0:
            comparisons += 1

            colors = [
                COLOR_SORTED if idx <= i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[j] = COLOR_COMPARING
            colors[j + 1] = COLOR_KEY
            yield arr, colors, comparisons, swaps, 4

            should_shift = (arr[j] < key) if descending else (arr[j] > key)
            if should_shift:
                arr[j + 1] = arr[j]
                swaps += 1

                colors = [
                    COLOR_SORTED if idx <= i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[j + 1] = COLOR_SWAPPING
                colors[j] = COLOR_KEY
                yield arr, colors, comparisons, swaps, 5
                j -= 1
            else:
                break

        arr[j + 1] = key
        if j + 1 != i:
            swaps += 1

        colors = [
            COLOR_SORTED if idx <= i else COLOR_DEFAULT
            for idx in range(n)
        ]
        colors[j + 1] = COLOR_KEY
        yield arr, colors, comparisons, swaps, 8

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, comparisons, swaps, 9


def merge_sort(arr: list[float], descending: bool = False):
    """
    Hàm sinh (Generator) mô phỏng thuật toán Merge Sort bằng đệ quy kết hợp yield from.
    Hỗ trợ cả Tăng dần (descending=False) và Giảm dần (descending=True).
    """
    stats = {"comparisons": 0, "swaps": 0}
    n = len(arr)

    def _merge(left: int, mid: int, right: int):
        left_part = arr[left : mid + 1]
        right_part = arr[mid + 1 : right + 1]

        colors = [COLOR_DEFAULT for _ in range(n)]
        for idx in range(left, mid + 1):
            colors[idx] = COLOR_LEFT_HALF
        for idx in range(mid + 1, right + 1):
            colors[idx] = COLOR_RIGHT_HALF
        yield arr, colors, stats["comparisons"], stats["swaps"], 5

        i = 0
        j = 0
        k = left

        while i < len(left_part) and j < len(right_part):
            stats["comparisons"] += 1

            colors = [COLOR_DEFAULT for _ in range(n)]
            for idx in range(left, mid + 1):
                colors[idx] = COLOR_LEFT_HALF
            for idx in range(mid + 1, right + 1):
                colors[idx] = COLOR_RIGHT_HALF
            for idx in range(left, k):
                colors[idx] = COLOR_SORTED
            colors[left + i] = COLOR_COMPARING
            colors[mid + 1 + j] = COLOR_COMPARING
            yield arr, colors, stats["comparisons"], stats["swaps"], 6

            pick_left = (
                (left_part[i] >= right_part[j])
                if descending
                else (left_part[i] <= right_part[j])
            )
            if pick_left:
                arr[k] = left_part[i]
                i += 1
                active_line = 7
            else:
                arr[k] = right_part[j]
                j += 1
                active_line = 8

            stats["swaps"] += 1

            colors = [COLOR_DEFAULT for _ in range(n)]
            for idx in range(left, k):
                colors[idx] = COLOR_SORTED
            for idx in range(k + 1, mid + 1):
                colors[idx] = COLOR_LEFT_HALF
            for idx in range(max(k + 1, mid + 1), right + 1):
                colors[idx] = COLOR_RIGHT_HALF
            colors[k] = COLOR_SWAPPING
            yield arr, colors, stats["comparisons"], stats["swaps"], active_line
            k += 1

        while i < len(left_part):
            arr[k] = left_part[i]
            stats["swaps"] += 1
            colors = [COLOR_DEFAULT for _ in range(n)]
            for idx in range(left, k):
                colors[idx] = COLOR_SORTED
            colors[k] = COLOR_SWAPPING
            yield arr, colors, stats["comparisons"], stats["swaps"], 9
            i += 1
            k += 1

        while j < len(right_part):
            arr[k] = right_part[j]
            stats["swaps"] += 1
            colors = [COLOR_DEFAULT for _ in range(n)]
            for idx in range(left, k):
                colors[idx] = COLOR_SORTED
            colors[k] = COLOR_SWAPPING
            yield arr, colors, stats["comparisons"], stats["swaps"], 9
            j += 1
            k += 1

        colors = [
            COLOR_SORTED if left <= idx <= right else COLOR_DEFAULT
            for idx in range(n)
        ]
        yield arr, colors, stats["comparisons"], stats["swaps"], 5

    def _merge_sort_recursive(left: int, right: int):
        if left >= right:
            return
        mid = (left + right) // 2

        colors = [COLOR_DEFAULT for _ in range(n)]
        for idx in range(left, mid + 1):
            colors[idx] = COLOR_LEFT_HALF
        for idx in range(mid + 1, right + 1):
            colors[idx] = COLOR_RIGHT_HALF
        yield arr, colors, stats["comparisons"], stats["swaps"], 2

        yield from _merge_sort_recursive(left, mid)
        yield from _merge_sort_recursive(mid + 1, right)
        yield from _merge(left, mid, right)

    yield from _merge_sort_recursive(0, n - 1)

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, stats["comparisons"], stats["swaps"], 10


def quick_sort(arr: list[float], descending: bool = False):
    """
    Hàm sinh (Generator) mô phỏng thuật toán Quick Sort (phân hoạch Lomuto) với yield from.
    Hỗ trợ cả Tăng dần (descending=False) và Giảm dần (descending=True).
    """
    stats = {"comparisons": 0, "swaps": 0}
    n = len(arr)
    sorted_indices: set[int] = set()

    def _make_colors(
        pivot_idx: int | None = None,
        comparing: int | None = None,
        swapping: tuple[int, int] | None = None,
    ):
        colors = [
            COLOR_SORTED if idx in sorted_indices else COLOR_DEFAULT
            for idx in range(n)
        ]
        if pivot_idx is not None:
            colors[pivot_idx] = COLOR_PIVOT
        if comparing is not None:
            colors[comparing] = COLOR_COMPARING
        if swapping is not None:
            colors[swapping[0]] = COLOR_SWAPPING
            colors[swapping[1]] = COLOR_SWAPPING
        return colors

    def _quick_sort_recursive(low: int, high: int):
        if low > high:
            return
        if low == high:
            sorted_indices.add(low)
            yield arr, _make_colors(), stats["comparisons"], stats["swaps"], 1
            return

        pivot = arr[high]
        yield arr, _make_colors(pivot_idx=high), stats["comparisons"], stats["swaps"], 2

        i = low - 1
        for j in range(low, high):
            stats["comparisons"] += 1
            yield arr, _make_colors(pivot_idx=high, comparing=j), stats["comparisons"], stats["swaps"], 5

            before_pivot = (arr[j] >= pivot) if descending else (arr[j] <= pivot)
            if before_pivot:
                i += 1
                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    stats["swaps"] += 1
                    yield arr, _make_colors(pivot_idx=high, swapping=(i, j)), stats["comparisons"], stats["swaps"], 6

        pivot_pos = i + 1
        if pivot_pos != high:
            arr[pivot_pos], arr[high] = arr[high], arr[pivot_pos]
            stats["swaps"] += 1
            yield arr, _make_colors(swapping=(pivot_pos, high)), stats["comparisons"], stats["swaps"], 7

        sorted_indices.add(pivot_pos)
        yield arr, _make_colors(), stats["comparisons"], stats["swaps"], 7

        yield from _quick_sort_recursive(low, pivot_pos - 1)
        yield from _quick_sort_recursive(pivot_pos + 1, high)

    yield from _quick_sort_recursive(0, n - 1)

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, stats["comparisons"], stats["swaps"], 10


# Bảng ánh xạ đầy đủ 5 thuật toán hiển thị trên giao diện
ALGORITHMS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}


def _bubble_sort_pure(arr: list[float], descending: bool = False) -> tuple[int, int]:
    """Phiên bản thuần (không yield / không tạo mảng màu) dùng để đo thời gian CPU thực tế."""
    n = len(arr)
    comparisons = 0
    swaps = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comparisons += 1
            if (arr[j] < arr[j + 1]) if descending else (arr[j] > arr[j + 1]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
        if not swapped:
            break
    return comparisons, swaps


def _selection_sort_pure(arr: list[float], descending: bool = False) -> tuple[int, int]:
    n = len(arr)
    comparisons = 0
    swaps = 0
    for i in range(n - 1):
        best_idx = i
        for j in range(i + 1, n):
            comparisons += 1
            if (arr[j] > arr[best_idx]) if descending else (arr[j] < arr[best_idx]):
                best_idx = j
        if best_idx != i:
            arr[i], arr[best_idx] = arr[best_idx], arr[i]
            swaps += 1
    return comparisons, swaps


def _insertion_sort_pure(arr: list[float], descending: bool = False) -> tuple[int, int]:
    n = len(arr)
    comparisons = 0
    swaps = 0
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if (arr[j] < key) if descending else (arr[j] > key):
                arr[j + 1] = arr[j]
                swaps += 1
                j -= 1
            else:
                break
        arr[j + 1] = key
        if j + 1 != i:
            swaps += 1
    return comparisons, swaps


def _merge_sort_pure(arr: list[float], descending: bool = False) -> tuple[int, int]:
    comparisons = 0
    swaps = 0

    def _sort(left: int, right: int):
        nonlocal comparisons, swaps
        if left >= right:
            return
        mid = (left + right) // 2
        _sort(left, mid)
        _sort(mid + 1, right)

        left_part = arr[left : mid + 1]
        right_part = arr[mid + 1 : right + 1]
        i = j = 0
        k = left
        while i < len(left_part) and j < len(right_part):
            comparisons += 1
            if (left_part[i] >= right_part[j]) if descending else (left_part[i] <= right_part[j]):
                arr[k] = left_part[i]
                i += 1
            else:
                arr[k] = right_part[j]
                j += 1
            swaps += 1
            k += 1
        while i < len(left_part):
            arr[k] = left_part[i]
            swaps += 1
            i += 1
            k += 1
        while j < len(right_part):
            arr[k] = right_part[j]
            swaps += 1
            j += 1
            k += 1

    _sort(0, len(arr) - 1)
    return comparisons, swaps


def _quick_sort_pure(arr: list[float], descending: bool = False) -> tuple[int, int]:
    comparisons = 0
    swaps = 0

    def _sort(low: int, high: int):
        nonlocal comparisons, swaps
        if low >= high:
            return
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            comparisons += 1
            if (arr[j] >= pivot) if descending else (arr[j] <= pivot):
                i += 1
                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    swaps += 1
        pivot_pos = i + 1
        if pivot_pos != high:
            arr[pivot_pos], arr[high] = arr[high], arr[pivot_pos]
            swaps += 1
        _sort(low, pivot_pos - 1)
        _sort(pivot_pos + 1, high)

    _sort(0, len(arr) - 1)
    return comparisons, swaps


PURE_ALGORITHMS = {
    "Bubble Sort": _bubble_sort_pure,
    "Selection Sort": _selection_sort_pure,
    "Insertion Sort": _insertion_sort_pure,
    "Merge Sort": _merge_sort_pure,
    "Quick Sort": _quick_sort_pure,
}


def benchmark_algorithm(algo_name: str, data: list[float], descending: bool = False) -> dict:
    """
    Đo thời gian thực thi CPU thuần thực tế (time.perf_counter tính theo ms, không tính chi phí
    yield/tạo mảng màu của hoạt ảnh), tổng số phép so sánh và số phép hoán đổi/gán.
    """
    algo_func = PURE_ALGORITHMS[algo_name]
    arr_copy = copy.deepcopy(data)

    start = time.perf_counter()
    comparisons, swaps = algo_func(arr_copy, descending=descending)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    return {
        "algorithm": algo_name,
        "time_ms": elapsed_ms,
        "comparisons": comparisons,
        "swaps": swaps,
        "sorted_array": arr_copy,
    }
