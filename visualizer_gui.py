"""
Mô-đun giao diện đồ họa người dùng và hiển thị hoạt ảnh (visualizer_gui.py).
- Xây dựng cửa sổ chính Tkinter (1000x650), Khung điều khiển (Control Frame) và Vùng đồ họa (Canvas).
- Xây dựng hàm khởi tạo mảng (ngẫu nhiên & thủ công) và hàm vẽ cột động draw_bars().
- Kết nối Generator bubble_sort() với vòng lặp sự kiện after() không chặn (Non-blocking Event Loop).
"""

import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    WINDOW_TITLE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    MIN_SIZE,
    MAX_SIZE,
    DEFAULT_SIZE,
    DEFAULT_DELAY_MS,
    COLOR_DEFAULT,
    COLOR_COMPARING,
    COLOR_SWAPPING,
    COLOR_SORTED,
    COLOR_CANVAS_BG,
    COLOR_BAR_OUTLINE,
    COLOR_TEXT,
)
from data_manager import DataManager
from sorting_algorithms import bubble_sort


class SortingVisualizerGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(False, False)

        # Khởi tạo bộ quản lý dữ liệu và các biến điều phối luồng chạy
        self.data_manager = DataManager()
        self.sort_generator = None
        self.after_id = None
        self.is_running = False

        # Dựng các thành phần giao diện
        self.setup_ui()

        # Tự động tạo mảng ngẫu nhiên mặc định khi mới khởi chạy chương trình
        self.generate_random_array()

    # =========================================================================
    # 1. XÂY DỰNG CỬA SỔ GIAO DIỆN CHÍNH (CONTROL FRAME & CANVAS)
    # =========================================================================
    def setup_ui(self):
        """Khởi tạo khung điều khiển phía trên, thanh chú giải màu và vùng vẽ Canvas ở trung tâm."""
        # 1. Khung điều khiển (Control Frame) ở phía trên cửa sổ
        control_frame = tk.LabelFrame(
            self.root,
            text=" Bảng Điều Khiển ",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=8,
        )
        control_frame.pack(fill=tk.X, padx=18, pady=(10, 5))

        # --- Dòng 1: Tạo mảng ngẫu nhiên & Các nút điều khiển chạy ---
        row1 = tk.Frame(control_frame)
        row1.pack(fill=tk.X, pady=4)

        tk.Label(
            row1,
            text=f"Số lượng phần tử n ({MIN_SIZE} - {MAX_SIZE}):",
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=(0, 6))

        self.entry_size = ttk.Entry(row1, width=8, font=("Segoe UI", 10))
        self.entry_size.insert(0, str(DEFAULT_SIZE))
        self.entry_size.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_random = tk.Button(
            row1,
            text="Tạo mảng ngẫu nhiên",
            font=("Segoe UI", 9, "bold"),
            bg="#3498DB",
            fg="white",
            activebackground="#2980B9",
            activeforeground="white",
            padx=10,
            pady=3,
            command=self.generate_random_array,
        )
        self.btn_random.pack(side=tk.LEFT, padx=(0, 20))

        # Nút Bắt đầu và Đặt lại
        self.btn_reset = tk.Button(
            row1,
            text="Đặt lại",
            font=("Segoe UI", 9, "bold"),
            bg="#7F8C8D",
            fg="white",
            activebackground="#616A6B",
            activeforeground="white",
            padx=12,
            pady=3,
            command=self.reset_array,
        )
        self.btn_reset.pack(side=tk.RIGHT, padx=(6, 0))

        self.btn_start = tk.Button(
            row1,
            text="Bắt đầu",
            font=("Segoe UI", 9, "bold"),
            bg="#27AE60",
            fg="white",
            activebackground="#1E8449",
            activeforeground="white",
            padx=14,
            pady=3,
            command=self.start_sort,
        )
        self.btn_start.pack(side=tk.RIGHT, padx=6)

        # --- Dòng 2: Nhập mảng thủ công ---
        row2 = tk.Frame(control_frame)
        row2.pack(fill=tk.X, pady=4)

        tk.Label(
            row2,
            text="Nhập giá trị mảng thủ công:",
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=(0, 6))

        self.entry_manual = ttk.Entry(row2, width=62, font=("Segoe UI", 10))
        self.entry_manual.insert(0, "45, 18, 72, 30, 90, 12, 60, 25, 84, 50")
        self.entry_manual.pack(side=tk.LEFT, padx=(0, 8), fill=tk.X, expand=True)

        self.btn_manual = tk.Button(
            row2,
            text="Nhập mảng thủ công",
            font=("Segoe UI", 9, "bold"),
            bg="#8E44AD",
            fg="white",
            activebackground="#71368A",
            activeforeground="white",
            padx=10,
            pady=3,
            command=self.load_manual_array,
        )
        self.btn_manual.pack(side=tk.LEFT)

        # 2. Thanh chú giải màu sắc (Legend) và Trạng thái hiện tại
        info_frame = tk.Frame(self.root)
        info_frame.pack(fill=tk.X, padx=20, pady=(2, 4))

        legend_items = [
            ("Chưa xét", COLOR_DEFAULT),
            ("Đang so sánh (Comparing)", COLOR_COMPARING),
            ("Đang hoán đổi (Swapping)", COLOR_SWAPPING),
            ("Đã đúng vị trí (Sorted)", COLOR_SORTED),
        ]
        for label_text, color_hex in legend_items:
            item = tk.Frame(info_frame)
            item.pack(side=tk.LEFT, padx=(0, 16))
            color_box = tk.Canvas(
                item, width=14, height=14, bg=color_hex, highlightthickness=1, highlightbackground="#333"
            )
            color_box.pack(side=tk.LEFT, padx=(0, 4))
            tk.Label(item, text=label_text, font=("Segoe UI", 9)).pack(side=tk.LEFT)

        self.lbl_status = tk.Label(
            info_frame,
            text="Trạng thái: Sẵn sàng",
            font=("Segoe UI", 9, "italic"),
            fg="#2C3E50",
        )
        self.lbl_status.pack(side=tk.RIGHT)

        # 3. Vùng đồ họa (Canvas) ở trung tâm cửa sổ
        self.canvas = tk.Canvas(
            self.root,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg=COLOR_CANVAS_BG,
            highlightthickness=1,
            highlightbackground="#BDC3C7",
        )
        self.canvas.pack(padx=18, pady=(4, 12))

    # =========================================================================
    # 2. HÀM KHỞI TẠO MẢNG VÀ VẼ CỘT ĐỘNG (draw_bars)
    # =========================================================================
    def generate_random_array(self):
        """Đọc số lượng n, sinh mảng ngẫu nhiên và vẽ lên Canvas."""
        self.stop_animation()

        raw_n = self.entry_size.get().strip()
        try:
            n = int(raw_n)
            arr = self.data_manager.generate_random_array(n)
        except ValueError as err:
            messagebox.showwarning("Dữ liệu không hợp lệ", str(err))
            return

        # Cập nhật luôn dãy số vừa sinh lên ô nhập thủ công để dễ quan sát
        self.entry_manual.delete(0, tk.END)
        self.entry_manual.insert(0, ", ".join(map(str, arr)))

        self.lbl_status.config(text=f"Trạng thái: Đã tạo mảng ngẫu nhiên ({len(arr)} phần tử)")
        self.draw_bars(arr)

    def load_manual_array(self):
        """Đọc dãy số người dùng nhập, kiểm tra hợp lệ và vẽ cột."""
        self.stop_animation()

        raw_text = self.entry_manual.get()
        try:
            arr = self.data_manager.parse_manual_input(raw_text)
        except ValueError as err:
            messagebox.showwarning("Lỗi nhập mảng thủ công", str(err))
            return

        # Đồng bộ lại ô hiển thị số lượng phần tử n
        self.entry_size.delete(0, tk.END)
        self.entry_size.insert(0, str(len(arr)))

        self.lbl_status.config(text=f"Trạng thái: Đã nạp mảng thủ công ({len(arr)} phần tử)")
        self.draw_bars(arr)

    def draw_bars(self, arr: list[int], color_list: list[str] | None = None):
        """
        Hàm vẽ cột động lên vùng đồ họa Canvas.
        - Tự động chia đều chiều rộng Canvas theo số lượng phần tử n.
        - Chuẩn hóa chiều cao từng cột theo tỷ lệ với giá trị lớn nhất (max_val).
        """
        self.canvas.delete("all")
        if not arr:
            return

        n = len(arr)
        max_val = max(arr) if max(arr) > 0 else 1

        # Thiết lập lề trong vùng Canvas
        margin_x = 24
        margin_top = 36
        margin_bottom = 24

        usable_width = CANVAS_WIDTH - (2 * margin_x)
        usable_height = CANVAS_HEIGHT - margin_top - margin_bottom

        slot_width = usable_width / n
        # Chừa khoảng trống giữa các cột (spacing) tỷ lệ theo kích thước mảng
        spacing = max(1.0, min(6.0, slot_width * 0.18))

        if color_list is None:
            color_list = [COLOR_DEFAULT] * n

        # Cỡ chữ hiển thị giá trị trên đỉnh cột tự động thu nhỏ khi n lớn
        font_size = 9 if n <= 30 else (7 if n <= 55 else 6)
        show_value_label = n <= 65

        for i, val in enumerate(arr):
            # Tính toán tọa độ hình chữ nhật (x0, y0) -> (x1, y1)
            x0 = margin_x + i * slot_width + (spacing / 2)
            x1 = margin_x + (i + 1) * slot_width - (spacing / 2)

            normalized_height = (val / max_val) * usable_height
            y1 = CANVAS_HEIGHT - margin_bottom
            y0 = y1 - max(normalized_height, 4)

            # Vẽ cột dữ liệu
            self.canvas.create_rectangle(
                x0,
                y0,
                x1,
                y1,
                fill=color_list[i],
                outline=COLOR_BAR_OUTLINE,
                width=1,
            )

            # Vẽ nhãn giá trị trên đầu cột
            if show_value_label:
                center_x = (x0 + x1) / 2
                self.canvas.create_text(
                    center_x,
                    y0 - 10,
                    text=str(val),
                    font=("Segoe UI", font_size, "bold"),
                    fill=COLOR_TEXT,
                )

        self.root.update_idletasks()

    # =========================================================================
    # 3. ĐIỀU PHỐI MÔ PHỎNG BUBBLE SORT VỚI GENERATOR VÀ after()
    # =========================================================================
    def start_sort(self):
        """Khởi tạo Generator Bubble Sort và kích hoạt vòng lặp after()."""
        if self.is_running:
            return

        if not self.data_manager.current_array:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu mảng để sắp xếp!")
            return

        self.is_running = True
        self.btn_start.config(state=tk.DISABLED)
        self.lbl_status.config(text="Trạng thái: Đang chạy mô phỏng Bubble Sort...")

        # Khởi tạo hàm sinh Generator cho thuật toán Bubble Sort
        self.sort_generator = bubble_sort(self.data_manager.current_array)
        self.animate_step()

    def animate_step(self):
        """Hàm điều phối vòng lặp sự kiện không chặn bằng phương thức after()."""
        if not self.is_running or self.sort_generator is None:
            return

        try:
            # Lấy trạng thái mảng và bảng màu ở bước kế tiếp từ Generator
            arr, colors = next(self.sort_generator)
            self.draw_bars(arr, colors)

            # Đặt lịch gọi bước tiếp theo sau khoảng trễ DEFAULT_DELAY_MS
            self.after_id = self.root.after(DEFAULT_DELAY_MS, self.animate_step)

        except StopIteration:
            # Khi Generator kết thúc (mảng đã sắp xếp hoàn tất)
            self.is_running = False
            self.after_id = None
            self.btn_start.config(state=tk.NORMAL)
            self.lbl_status.config(text="Trạng thái: Đã sắp xếp hoàn tất (Bubble Sort)!")

    def reset_array(self):
        """Dừng mô phỏng (nếu đang chạy) và đưa mảng về trạng thái ban đầu."""
        self.stop_animation()
        arr = self.data_manager.reset_array()
        self.draw_bars(arr)
        self.lbl_status.config(text="Trạng thái: Đã đặt lại mảng về trạng thái ban đầu")

    def stop_animation(self):
        """Hủy bộ định thời after() hiện tại để tránh xung đột luồng sự kiện."""
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.is_running = False
        self.sort_generator = None
        if hasattr(self, "btn_start"):
            self.btn_start.config(state=tk.NORMAL)
