"""
Mô-đun cài đặt các thuật toán sắp xếp sử dụng cơ chế hàm sinh Generator (yield).
Mỗi bước yield trả về bộ 4 giá trị:
    (mảng_hiện_tại, danh_sách_màu_của_từng_cột, số_lần_so_sánh, số_lần_hoán_đổi_gán)
"""

from config import (
    COLOR_DEFAULT,
    COLOR_COMPARING,
    COLOR_SWAPPING,
    COLOR_MIN,
    COLOR_KEY,
    COLOR_SORTED,
)


def bubble_sort(arr: list[int]):
    """
    Hàm sinh (Generator) mô phỏng từng bước thuật toán Bubble Sort (có cờ dừng sớm).
    """
    n = len(arr)
    comparisons = 0
    swaps = 0

    for i in range(n - 1):
        swapped = False

        for j in range(n - 1 - i):
            comparisons += 1

            # 1. Trạng thái ĐANG SO SÁNH cặp phần tử kề nhau A[j] và A[j + 1] (Màu Vàng)
            colors = [
                COLOR_SORTED if idx >= n - i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[j] = COLOR_COMPARING
            colors[j + 1] = COLOR_COMPARING
            yield arr, colors, comparisons, swaps

            # Kiểm tra nếu sai thứ tự thì hoán đổi
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True

                # 2. Trạng thái ĐANG HOÁN ĐỔI vị trí hai cột (Màu Đỏ)
                colors = [
                    COLOR_SORTED if idx >= n - i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[j] = COLOR_SWAPPING
                colors[j + 1] = COLOR_SWAPPING
                yield arr, colors, comparisons, swaps

        # Nếu không có phép hoán đổi nào xảy ra trong lượt duyệt -> Mảng đã có thứ tự, dừng sớm
        if not swapped:
            break

    # 3. Trạng thái HOÀN TẤT SẮP XẾP: Tất cả các cột chuyển sang màu Xanh lá cây
    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, comparisons, swaps


def selection_sort(arr: list[int]):
    """
    Hàm sinh (Generator) mô phỏng từng bước thuật toán Selection Sort.
    - Màu Cam (COLOR_MIN): Phần tử nhỏ nhất tạm thời (min_idx).
    - Màu Vàng (COLOR_COMPARING): Con trỏ j đang quét qua đoạn chưa sắp xếp.
    - Màu Đỏ (COLOR_SWAPPING): Hoán đổi tối đa 1 lần ở cuối mỗi lượt duyệt.
    - Màu Xanh lá (COLOR_SORTED): Các phần tử đã cố định vị trí ở đầu mảng.
    """
    n = len(arr)
    comparisons = 0
    swaps = 0

    for i in range(n - 1):
        min_idx = i

        # Đánh dấu phần tử min_idx ban đầu bằng màu Cam
        colors = [
            COLOR_SORTED if idx < i else COLOR_DEFAULT
            for idx in range(n)
        ]
        colors[min_idx] = COLOR_MIN
        yield arr, colors, comparisons, swaps

        for j in range(i + 1, n):
            comparisons += 1

            # Con trỏ j (Màu Vàng) quét so sánh với min_idx (Màu Cam)
            colors = [
                COLOR_SORTED if idx < i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[min_idx] = COLOR_MIN
            colors[j] = COLOR_COMPARING
            yield arr, colors, comparisons, swaps

            if arr[j] < arr[min_idx]:
                min_idx = j
                # Cập nhật vị trí min_idx mới (Màu Cam)
                colors = [
                    COLOR_SORTED if idx < i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[min_idx] = COLOR_MIN
                yield arr, colors, comparisons, swaps

        # Hoán đổi cuối lượt nếu tìm thấy phần tử nhỏ hơn arr[i]
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            swaps += 1

            colors = [
                COLOR_SORTED if idx < i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[i] = COLOR_SWAPPING
            colors[min_idx] = COLOR_SWAPPING
            yield arr, colors, comparisons, swaps

        # Khóa vị trí phần tử vừa đưa về đầu đoạn (Màu Xanh lá)
        colors = [
            COLOR_SORTED if idx <= i else COLOR_DEFAULT
            for idx in range(n)
        ]
        yield arr, colors, comparisons, swaps

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, comparisons, swaps


def insertion_sort(arr: list[int]):
    """
    Hàm sinh (Generator) mô phỏng từng bước thuật toán Insertion Sort.
    - Màu Tím (COLOR_KEY): Phần tử khóa (key) đang được rút ra để chèn.
    - Màu Vàng (COLOR_COMPARING): Phần tử trong dãy con phía trước đang so sánh với key.
    - Màu Đỏ (COLOR_SWAPPING): Dịch chuyển phần tử lớn hơn key sang phải 1 vị trí.
    - Màu Xanh lá (COLOR_SORTED): Dãy con đã có thứ tự phía trước.
    """
    n = len(arr)
    comparisons = 0
    swaps = 0

    for i in range(1, n):
        key = arr[i]
        j = i - 1

        # Đánh dấu phần tử khóa (key) tại vị trí i bằng màu Tím
        colors = [
            COLOR_SORTED if idx < i else COLOR_DEFAULT
            for idx in range(n)
        ]
        colors[i] = COLOR_KEY
        yield arr, colors, comparisons, swaps

        while j >= 0:
            comparisons += 1

            # So sánh lùi arr[j] (Màu Vàng) với khóa key (vị trí trống j + 1 màu Tím)
            colors = [
                COLOR_SORTED if idx <= i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[j] = COLOR_COMPARING
            colors[j + 1] = COLOR_KEY
            yield arr, colors, comparisons, swaps

            if arr[j] > key:
                # Dịch chuyển phần tử lớn hơn key sang phải 1 vị trí (Màu Đỏ)
                arr[j + 1] = arr[j]
                swaps += 1

                colors = [
                    COLOR_SORTED if idx <= i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[j + 1] = COLOR_SWAPPING
                colors[j] = COLOR_KEY
                yield arr, colors, comparisons, swaps
                j -= 1
            else:
                break

        # Chèn key vào đúng vị trí j + 1
        arr[j + 1] = key
        if j + 1 != i:
            swaps += 1

        colors = [
            COLOR_SORTED if idx <= i else COLOR_DEFAULT
            for idx in range(n)
        ]
        colors[j + 1] = COLOR_KEY
        yield arr, colors, comparisons, swaps

    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors, comparisons, swaps


def merge_sort(arr: list[int]):
    """Thuật toán Sắp xếp trộn (Merge Sort)."""
    raise NotImplementedError("Merge Sort chưa được cài đặt.")


def quick_sort(arr: list[int]):
    """Thuật toán Sắp xếp nhanh (Quick Sort)."""
    raise NotImplementedError("Quick Sort chưa được cài đặt.")


# Bảng ánh xạ tên thuật toán hiển thị trên giao diện tới hàm Generator tương ứng
ALGORITHMS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
}
