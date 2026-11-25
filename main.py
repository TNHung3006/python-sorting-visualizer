"""
Điểm khởi chạy chính của chương trình (main.py).
Đề tài: Xây dựng chương trình mô phỏng 5 thuật toán sắp xếp bằng Python.
Sinh viên thực hiện: Trần Ngọc Hùng - MSSV: 66131218 - Lớp: 66.CNPM
Giảng viên hướng dẫn: Bùi Thị Hồng Minh
"""

import tkinter as tk
from visualizer_gui import SortingVisualizerGUI


def main():
    root = tk.Tk()
    app = SortingVisualizerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
