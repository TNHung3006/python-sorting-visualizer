"""
Mô-đun giao diện đồ họa người dùng và hiển thị hoạt ảnh (visualizer_gui.py).
- Khung điều khiển tương tác: Chọn thuật toán (Combobox), khởi tạo mảng (ngẫu nhiên & thủ công),
  thanh trượt tốc độ (1 - 1000 ms), điều khiển luồng chạy (Bắt đầu, Tạm dừng/Tiếp tục, Từng bước, Đặt lại).
- Bộ đếm thông số thời gian thực (Comparisons, Swaps/Writes) và chú giải màu sắc (Legend).
- Vùng đồ họa Canvas vẽ cột động draw_bars() kết nối vòng lặp sự kiện không chặn after().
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
    MIN_DELAY_MS,
    MAX_DELAY_MS,
    DEFAULT_DELAY_MS,
    COLOR_DEFAULT,
    COLOR_COMPARING,
    COLOR_SWAPPING,
    COLOR_MIN,
    COLOR_KEY,
    COLOR_SORTED,
    COLOR_CANVAS_BG,
    COLOR_BAR_OUTLINE,
    COLOR_TEXT,
)
from data_manager import DataManager
from sorting_algorithms import ALGORITHMS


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
        self.is_paused = False
        self.delay_ms = DEFAULT_DELAY_MS
        self.comparisons = 0
        self.swaps = 0

        # Dựng các thành phần giao diện
        self.setup_ui()

        # Tự động tạo mảng ngẫu nhiên mặc định khi mới khởi chạy chương trình
        self.generate_random_array()

    # =========================================================================
    # 1. XÂY DỰNG CỬA SỔ GIAO DIỆN CHÍNH (CONTROL FRAME, STATS, LEGEND & CANVAS)
    # =========================================================================
    def setup_ui(self):
        """Khởi tạo khung điều khiển, thanh thống kê bộ đếm, chú giải màu và vùng vẽ Canvas."""
        # 1. Khung điều khiển (Control Frame) ở phía trên cửa sổ
        control_frame = tk.LabelFrame(
            self.root,
            text=" Bảng Điều Khiển ",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=6,
        )
        control_frame.pack(fill=tk.X, padx=18, pady=(8, 4))

        # --- Hàng 1: Chọn thuật toán & Các nút điều khiển luồng chạy ---
        row1 = tk.Frame(control_frame)
        row1.pack(fill=tk.X, pady=3)

        tk.Label(
            row1,
            text="Thuật toán:",
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 6))

        self.algorithm_var = tk.StringVar(value="Bubble Sort")
        self.combo_algorithm = ttk.Combobox(
            row1,
            textvariable=self.algorithm_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=18,
            font=("Segoe UI", 10),
        )
        self.combo_algorithm.pack(side=tk.LEFT, padx=(0, 16))
        self.combo_algorithm.bind("<<ComboboxSelected>>", self.on_algorithm_change)

        # Các nút điều hướng luồng chạy (đặt bên phải hàng 1)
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

        self.btn_step = tk.Button(
            row1,
            text="Từng bước (Step)",
            font=("Segoe UI", 9, "bold"),
            bg="#2980B9",
            fg="white",
            activebackground="#1F618D",
            activeforeground="white",
            padx=12,
            pady=3,
            command=self.step_sort,
        )
        self.btn_step.pack(side=tk.RIGHT, padx=6)

        self.btn_pause = tk.Button(
            row1,
            text="Tạm dừng",
            font=("Segoe UI", 9, "bold"),
            bg="#F39C12",
            fg="white",
            activebackground="#D68910",
            activeforeground="white",
            padx=12,
            pady=3,
            state=tk.DISABLED,
            command=self.toggle_pause,
        )
        self.btn_pause.pack(side=tk.RIGHT, padx=6)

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

        # --- Hàng 2: Khởi tạo mảng ngẫu nhiên & Nhập mảng thủ công ---
        row2 = tk.Frame(control_frame)
        row2.pack(fill=tk.X, pady=3)

        tk.Label(
            row2,
            text=f"Số phần tử n ({MIN_SIZE}-{MAX_SIZE}):",
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, padx=(0, 5))

        self.entry_size = ttk.Entry(row2, width=6, font=("Segoe UI", 9))
        self.entry_size.insert(0, str(DEFAULT_SIZE))
        self.entry_size.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_random = tk.Button(
            row2,
            text="Tạo ngẫu nhiên",
            font=("Segoe UI", 9, "bold"),
            bg="#3498DB",
            fg="white",
            activebackground="#2980B9",
            activeforeground="white",
            padx=8,
            pady=2,
            command=self.generate_random_array,
        )
        self.btn_random.pack(side=tk.LEFT, padx=(0, 14))

        tk.Label(
            row2,
            text="Nhập thủ công:",
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, padx=(0, 5))

        self.entry_manual = ttk.Entry(row2, font=("Segoe UI", 9))
        self.entry_manual.insert(0, "45, 18, 72, 30, 90, 12, 60, 25, 84, 50")
        self.entry_manual.pack(side=tk.LEFT, padx=(0, 6), fill=tk.X, expand=True)

        self.btn_manual = tk.Button(
            row2,
            text="Nhập mảng",
            font=("Segoe UI", 9, "bold"),
            bg="#8E44AD",
            fg="white",
            activebackground="#71368A",
            activeforeground="white",
            padx=8,
            pady=2,
            command=self.load_manual_array,
        )
        self.btn_manual.pack(side=tk.LEFT)

        # --- Hàng 3: Thanh trượt điều chỉnh tốc độ mô phỏng (1 ms - 1000 ms) ---
        row3 = tk.Frame(control_frame)
        row3.pack(fill=tk.X, pady=(3, 1))

        tk.Label(
            row3,
            text=f"Tốc độ mô phỏng (Delay {MIN_DELAY_MS}–{MAX_DELAY_MS} ms):",
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(row3, text="Nhanh", font=("Segoe UI", 8, "italic"), fg="#566573").pack(
            side=tk.LEFT, padx=(0, 4)
        )

        self.speed_var = tk.IntVar(value=DEFAULT_DELAY_MS)
        self.scale_speed = ttk.Scale(
            row3,
            from_=MIN_DELAY_MS,
            to=MAX_DELAY_MS,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            length=360,
            command=self.on_speed_change,
        )
        self.scale_speed.pack(side=tk.LEFT, padx=4)

        tk.Label(row3, text="Chậm", font=("Segoe UI", 8, "italic"), fg="#566573").pack(
            side=tk.LEFT, padx=(4, 12)
        )

        self.lbl_speed_value = tk.Label(
            row3,
            text=f"{DEFAULT_DELAY_MS} ms",
            font=("Segoe UI", 9, "bold"),
            fg="#1F618D",
            width=8,
            anchor="w",
        )
        self.lbl_speed_value.pack(side=tk.LEFT)

        # 2. Thanh bộ đếm thông số thực nghiệm (Comparisons, Swaps) & Trạng thái
        stats_frame = tk.Frame(self.root, bg="#F4F6F7", bd=1, relief=tk.GROOVE)
        stats_frame.pack(fill=tk.X, padx=18, pady=(2, 3))

        self.lbl_comparisons = tk.Label(
            stats_frame,
            text="So sánh (Comparisons): 0",
            font=("Segoe UI", 9, "bold"),
            fg="#1B4F72",
            bg="#F4F6F7",
            padx=10,
            pady=4,
        )
        self.lbl_comparisons.pack(side=tk.LEFT)

        tk.Label(stats_frame, text="|", bg="#F4F6F7", fg="#ABB2B9").pack(side=tk.LEFT)

        self.lbl_swaps = tk.Label(
            stats_frame,
            text="Hoán đổi / Gán (Swaps): 0",
            font=("Segoe UI", 9, "bold"),
            fg="#922B21",
            bg="#F4F6F7",
            padx=10,
            pady=4,
        )
        self.lbl_swaps.pack(side=tk.LEFT)

        self.lbl_status = tk.Label(
            stats_frame,
            text="Trạng thái: Sẵn sàng",
            font=("Segoe UI", 9, "italic"),
            fg="#2C3E50",
            bg="#F4F6F7",
            padx=10,
            pady=4,
        )
        self.lbl_status.pack(side=tk.RIGHT)

        # 3. Thanh chú giải màu sắc (Legend) đầy đủ cho 3 thuật toán
        legend_frame = tk.Frame(self.root)
        legend_frame.pack(fill=tk.X, padx=20, pady=(1, 3))

        legend_items = [
            ("Chưa xét", COLOR_DEFAULT),
            ("Đang so sánh", COLOR_COMPARING),
            ("Hoán đổi / Dịch chuyển", COLOR_SWAPPING),
            ("Min (Selection)", COLOR_MIN),
            ("Key (Insertion)", COLOR_KEY),
            ("Đã đúng vị trí", COLOR_SORTED),
        ]
        for label_text, color_hex in legend_items:
            item = tk.Frame(legend_frame)
            item.pack(side=tk.LEFT, padx=(0, 14))
            color_box = tk.Canvas(
                item,
                width=13,
                height=13,
                bg=color_hex,
                highlightthickness=1,
                highlightbackground="#333",
            )
            color_box.pack(side=tk.LEFT, padx=(0, 4))
            tk.Label(item, text=label_text, font=("Segoe UI", 9)).pack(side=tk.LEFT)

        # 4. Vùng đồ họa (Canvas) ở trung tâm cửa sổ
        self.canvas = tk.Canvas(
            self.root,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg=COLOR_CANVAS_BG,
            highlightthickness=1,
            highlightbackground="#BDC3C7",
        )
        self.canvas.pack(padx=18, pady=(3, 10))

    # =========================================================================
    # 2. HÀM KHỞI TẠO MẢNG, CẬP NHẬT THÔNG SỐ VÀ VẼ CỘT ĐỘNG (draw_bars)
    # =========================================================================
    def update_counters(self, comparisons: int, swaps: int):
        """Cập nhật hiển thị bộ đếm số lần so sánh và số lần hoán đổi/gán mảng."""
        self.comparisons = comparisons
        self.swaps = swaps
        self.lbl_comparisons.config(text=f"So sánh (Comparisons): {comparisons}")
        self.lbl_swaps.config(text=f"Hoán đổi / Gán (Swaps): {swaps}")

    def on_speed_change(self, value):
        """Cập nhật tức thời độ trễ delay_ms khi người dùng kéo thanh trượt tốc độ."""
        self.delay_ms = max(MIN_DELAY_MS, min(MAX_DELAY_MS, int(float(value))))
        self.lbl_speed_value.config(text=f"{self.delay_ms} ms")

    def on_algorithm_change(self, event=None):
        """
        Tự động dừng tiến trình cũ và khôi phục mảng gốc khi người dùng đổi thuật toán
        để đảm bảo đối sánh công bằng trên cùng dữ liệu đầu vào.
        """
        self.stop_animation()
        self.update_counters(0, 0)
        arr = self.data_manager.reset_array()
        self.draw_bars(arr)
        algo_name = self.algorithm_var.get()
        self.lbl_status.config(text=f"Trạng thái: Đã chọn thuật toán {algo_name}")

    def generate_random_array(self):
        """Đọc số lượng n, sinh mảng ngẫu nhiên và vẽ lên Canvas."""
        self.stop_animation()
        self.update_counters(0, 0)

        raw_n = self.entry_size.get().strip()
        try:
            n = int(raw_n)
            arr = self.data_manager.generate_random_array(n)
        except ValueError as err:
            messagebox.showwarning("Dữ liệu không hợp lệ", str(err))
            return

        self.entry_manual.delete(0, tk.END)
        self.entry_manual.insert(0, ", ".join(map(str, arr)))

        self.lbl_status.config(
            text=f"Trạng thái: Đã tạo mảng ngẫu nhiên ({len(arr)} phần tử)"
        )
        self.draw_bars(arr)

    def load_manual_array(self):
        """Đọc dãy số người dùng nhập, kiểm tra hợp lệ và vẽ cột."""
        self.stop_animation()
        self.update_counters(0, 0)

        raw_text = self.entry_manual.get()
        try:
            arr = self.data_manager.parse_manual_input(raw_text)
        except ValueError as err:
            messagebox.showwarning("Lỗi nhập mảng thủ công", str(err))
            return

        self.entry_size.delete(0, tk.END)
        self.entry_size.insert(0, str(len(arr)))

        self.lbl_status.config(
            text=f"Trạng thái: Đã nạp mảng thủ công ({len(arr)} phần tử)"
        )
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

        margin_x = 24
        margin_top = 32
        margin_bottom = 20

        usable_width = CANVAS_WIDTH - (2 * margin_x)
        usable_height = CANVAS_HEIGHT - margin_top - margin_bottom

        slot_width = usable_width / n
        spacing = max(1.0, min(6.0, slot_width * 0.18))

        if color_list is None:
            color_list = [COLOR_DEFAULT] * n

        font_size = 9 if n <= 30 else (7 if n <= 55 else 6)
        show_value_label = n <= 65

        for i, val in enumerate(arr):
            x0 = margin_x + i * slot_width + (spacing / 2)
            x1 = margin_x + (i + 1) * slot_width - (spacing / 2)

            normalized_height = (val / max_val) * usable_height
            y1 = CANVAS_HEIGHT - margin_bottom
            y0 = y1 - max(normalized_height, 4)

            self.canvas.create_rectangle(
                x0,
                y0,
                x1,
                y1,
                fill=color_list[i],
                outline=COLOR_BAR_OUTLINE,
                width=1,
            )

            if show_value_label:
                center_x = (x0 + x1) / 2
                self.canvas.create_text(
                    center_x,
                    y0 - 9,
                    text=str(val),
                    font=("Segoe UI", font_size, "bold"),
                    fill=COLOR_TEXT,
                )

        self.root.update_idletasks()

    # =========================================================================
    # 3. ĐIỀU PHỐI MÔ PHỎNG VỚI GENERATOR, after(), PAUSE/RESUME VÀ STEP
    # =========================================================================
    def start_sort(self):
        """Khởi chạy mô phỏng thuật toán đang chọn (hoặc tiếp tục nếu đang tạm dừng)."""
        if self.is_running and self.is_paused:
            self.toggle_pause()
            return

        if self.is_running:
            return

        if not self.data_manager.current_array:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu mảng để sắp xếp!")
            return

        algo_name = self.algorithm_var.get()
        algo_func = ALGORITHMS[algo_name]

        self.update_counters(0, 0)
        self.sort_generator = algo_func(self.data_manager.current_array)
        self.is_running = True
        self.is_paused = False

        self.btn_start.config(state=tk.DISABLED)
        self.btn_pause.config(state=tk.NORMAL, text="Tạm dừng")
        self.lbl_status.config(text=f"Trạng thái: Đang chạy mô phỏng {algo_name}...")

        self.animate_step()

    def toggle_pause(self):
        """Chuyển đổi giữa trạng thái Tạm dừng (Pause) và Tiếp tục (Resume)."""
        if not self.is_running or self.sort_generator is None:
            return

        algo_name = self.algorithm_var.get()

        if not self.is_paused:
            # Tạm dừng: hủy lịch after() nhưng giữ nguyên Generator
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.is_paused = True
            self.btn_pause.config(text="Tiếp tục")
            self.lbl_status.config(text=f"Trạng thái: Đã tạm dừng ({algo_name})")
        else:
            # Tiếp tục chạy từ bước hiện tại của Generator
            self.is_paused = False
            self.btn_pause.config(text="Tạm dừng")
            self.lbl_status.config(text=f"Trạng thái: Đang chạy mô phỏng {algo_name}...")
            self.animate_step()

    def step_sort(self):
        """Chạy đúng 1 bước đơn lẻ của Generator để quan sát chậm từng phép toán."""
        if not self.data_manager.current_array:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu mảng để sắp xếp!")
            return

        algo_name = self.algorithm_var.get()

        # Nếu chưa khởi tạo Generator -> khởi tạo mới ở chế độ tạm dừng
        if self.sort_generator is None:
            algo_func = ALGORITHMS[algo_name]
            self.update_counters(0, 0)
            self.sort_generator = algo_func(self.data_manager.current_array)
            self.is_running = True
            self.is_paused = True
            self.btn_start.config(state=tk.DISABLED)
            self.btn_pause.config(state=tk.NORMAL, text="Tiếp tục")
        elif not self.is_paused:
            # Nếu đang chạy tự động -> chuyển sang tạm dừng trước khi đi từng bước
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.is_paused = True
            self.btn_pause.config(text="Tiếp tục")

        has_more = self.execute_single_step()
        if has_more:
            self.lbl_status.config(text=f"Trạng thái: Đang chạy từng bước ({algo_name})")

    def execute_single_step(self) -> bool:
        """Thực thi đúng 1 lệnh next() trên Generator và cập nhật Canvas + bộ đếm."""
        if self.sort_generator is None:
            return False

        try:
            arr, colors, comparisons, swaps = next(self.sort_generator)
            self.update_counters(comparisons, swaps)
            self.draw_bars(arr, colors)
            return True
        except StopIteration:
            algo_name = self.algorithm_var.get()
            self.is_running = False
            self.is_paused = False
            self.after_id = None
            self.sort_generator = None
            self.btn_start.config(state=tk.NORMAL)
            self.btn_pause.config(state=tk.DISABLED, text="Tạm dừng")
            self.lbl_status.config(
                text=f"Trạng thái: Đã sắp xếp hoàn tất ({algo_name})!"
            )
            return False

    def animate_step(self):
        """Hàm điều phối vòng lặp sự kiện không chặn bằng phương thức after()."""
        if not self.is_running or self.is_paused or self.sort_generator is None:
            return

        has_more = self.execute_single_step()
        if has_more and self.is_running and not self.is_paused:
            self.after_id = self.root.after(self.delay_ms, self.animate_step)

    def reset_array(self):
        """Dừng mô phỏng (nếu đang chạy), đưa mảng và bộ đếm về trạng thái ban đầu."""
        self.stop_animation()
        self.update_counters(0, 0)
        arr = self.data_manager.reset_array()
        self.draw_bars(arr)
        self.lbl_status.config(text="Trạng thái: Đã đặt lại mảng về trạng thái ban đầu")

    def stop_animation(self):
        """Hủy bộ định thời after() hiện tại và giải phóng Generator để tránh xung đột luồng."""
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.is_running = False
        self.is_paused = False
        self.sort_generator = None
        if hasattr(self, "btn_start"):
            self.btn_start.config(state=tk.NORMAL)
        if hasattr(self, "btn_pause"):
            self.btn_pause.config(state=tk.DISABLED, text="Tạm dừng")
