"""
Mô-đun cấu hình hằng số toàn cục cho chương trình mô phỏng 5 thuật toán sắp xếp.
Đề tài: Xây dựng chương trình mô phỏng 5 thuật toán sắp xếp bằng Python.
"""

# 1. Cấu hình cửa sổ giao diện chính (Tkinter GUI)
WINDOW_TITLE = "Chương trình Mô phỏng Thuật toán Sắp xếp"
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 650

# Cấu hình kích thước vùng vẽ đồ họa (Canvas)
CANVAS_WIDTH = 960
CANVAS_HEIGHT = 480

# 2. Cấu hình giới hạn dữ liệu mảng đầu vào
MIN_SIZE = 5
MAX_SIZE = 100
DEFAULT_SIZE = 20

MIN_VAL = 5
MAX_VAL = 100

# Tốc độ mô phỏng mặc định (mili-giây)
DEFAULT_DELAY_MS = 80

# 3. Quy ước màu sắc trạng thái các cột
COLOR_DEFAULT = "#5DADE2"     # Xanh dương nhạt: Chưa xét
COLOR_COMPARING = "#F4D03F"   # Vàng: Đang so sánh (comparing)
COLOR_SWAPPING = "#E74C3C"    # Đỏ: Đang hoán đổi (swapping)
COLOR_SORTED = "#2ECC71"      # Xanh lá cây: Đã đúng vị trí (sorted)

# Màu nền và giao diện
COLOR_CANVAS_BG = "#FFFFFF"
COLOR_BAR_OUTLINE = "#2C3E50"
COLOR_TEXT = "#1B2631"
