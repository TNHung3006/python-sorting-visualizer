"""
Mô-đun cài đặt các thuật toán sắp xếp sử dụng cơ chế hàm sinh Generator (yield).
"""

from config import (
    COLOR_DEFAULT,
    COLOR_COMPARING,
    COLOR_SWAPPING,
    COLOR_SORTED,
)


def bubble_sort(arr: list[int]):
    """
    Hàm sinh (Generator) mô phỏng từng bước thuật toán Bubble Sort.
    Mỗi bước yield trả về: (mảng_hiện_tại, danh_sách_màu_của_từng_cột)
    Quy ước màu:
      - COLOR_DEFAULT   : Chưa xét (Xanh dương nhạt)
      - COLOR_COMPARING : Đang so sánh A[j] và A[j+1] (Vàng)
      - COLOR_SWAPPING  : Đang hoán đổi hai phần tử sai thứ tự (Đỏ)
      - COLOR_SORTED    : Đã đúng vị trí cuối mảng (Xanh lá cây)
    """
    n = len(arr)

    for i in range(n - 1):
        swapped = False

        for j in range(n - 1 - i):
            # 1. Trạng thái ĐANG SO SÁNH cặp phần tử kề nhau A[j] và A[j + 1] (Màu Vàng)
            colors = [
                COLOR_SORTED if idx >= n - i else COLOR_DEFAULT
                for idx in range(n)
            ]
            colors[j] = COLOR_COMPARING
            colors[j + 1] = COLOR_COMPARING
            yield arr, colors

            # Kiểm tra nếu sai thứ tự thì hoán đổi
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

                # 2. Trạng thái ĐANG HOÁN ĐỔI vị trí hai cột (Màu Đỏ)
                colors = [
                    COLOR_SORTED if idx >= n - i else COLOR_DEFAULT
                    for idx in range(n)
                ]
                colors[j] = COLOR_SWAPPING
                colors[j + 1] = COLOR_SWAPPING
                yield arr, colors

        # Nếu không có phép hoán đổi nào xảy ra trong lượt duyệt -> Mảng đã có thứ tự, dừng sớm
        if not swapped:
            break

    # 3. Trạng thái HOÀN TẤT SẮP XẾP: Tất cả các cột chuyển sang màu Xanh lá cây
    final_colors = [COLOR_SORTED for _ in range(n)]
    yield arr, final_colors


def selection_sort(arr: list[int]):
    """Thuật toán Sắp xếp chọn (Selection Sort)."""
    raise NotImplementedError("Selection Sort chưa được cài đặt.")


def insertion_sort(arr: list[int]):
    """Thuật toán Sắp xếp chèn (Insertion Sort)."""
    raise NotImplementedError("Insertion Sort chưa được cài đặt.")


def merge_sort(arr: list[int]):
    """Thuật toán Sắp xếp trộn (Merge Sort)."""
    raise NotImplementedError("Merge Sort chưa được cài đặt.")


def quick_sort(arr: list[int]):
    """Thuật toán Sắp xếp nhanh (Quick Sort)."""
    raise NotImplementedError("Quick Sort chưa được cài đặt.")
