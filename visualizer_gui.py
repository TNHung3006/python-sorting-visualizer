"""
Mô-đun giao diện đồ họa người dùng và hiển thị hoạt ảnh (visualizer_gui.py).
Bao gồm 2 Tab (ttk.Notebook):
  - Tab 1 (Mô phỏng trực quan): Đủ 5 thuật toán, phân phối mảng (Ngẫu nhiên / Gần sắp xếp / Đảo ngược),
    hỗ trợ số thực/số âm, nạp tệp (.txt/.csv), điều khiển tốc độ 1-1000ms, Bắt đầu / Tạm dừng /
    Quay lùi (Step Back) / Bước tới (Step Forward) / Đặt lại, bộ đếm thông số và khung Code Panel đồng bộ.
  - Tab 2 (So sánh 2 thuật toán): Chạy đua song song 2 thuật toán bất kỳ trên cùng bản sao mảng gốc
    (copy.deepcopy), đối chiếu thời gian thực thi thực tế (time.perf_counter), Comparisons và Swaps.
"""

import copy
import re
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font as tkfont

from config import (
    WINDOW_TITLE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    COMPARE_CANVAS_WIDTH,
    COMPARE_CANVAS_HEIGHT,
    MIN_SIZE,
    MAX_SIZE,
    DEFAULT_SIZE,
    DISTRIBUTION_MODES,
    SORT_ORDERS,
    MIN_DELAY_MS,
    MAX_DELAY_MS,
    DEFAULT_DELAY_MS,
    COLOR_DEFAULT,
    COLOR_COMPARING,
    COLOR_SWAPPING,
    COLOR_KEY,
    COLOR_LEFT_HALF,
    COLOR_RIGHT_HALF,
    COLOR_PIVOT,
    COLOR_SORTED,
    COLOR_CANVAS_BG,
    COLOR_BAR_OUTLINE,
    COLOR_TEXT,
    COLOR_ZERO_LINE,
    COLOR_APP_BG,
    COLOR_PANEL_BG,
    COLOR_STATS_BG,
    COLOR_SUMMARY_BG,
    COLOR_BORDER,
    COLOR_MUTED_TEXT,
    COLOR_CODE_BG,
    COLOR_CODE_FG,
    COLOR_CODE_HIGHLIGHT,
    COLOR_CODE_LINENUM,
    COLOR_CODE_KEYWORD,
    COLOR_CODE_DEF,
    COLOR_CODE_FUNC,
    COLOR_CODE_NUMBER,
    COLOR_CODE_COMMENT,
    CODE_LANGUAGES,
    PSEUDOCODE_BY_LANG,
)
from data_manager import DataManager, format_number
from sorting_algorithms import ALGORITHMS, benchmark_algorithm


class RoundedButton(tk.Canvas):
    """Nút bấm bo góc hiện đại bằng Tkinter Canvas, có hiệu ứng Hover/Click và trạng thái Disabled sắc nét."""

    def __init__(
        self,
        parent,
        text: str,
        command=None,
        bg: str = "#3498DB",
        hover_bg: str = "#2980B9",
        fg: str = "#FFFFFF",
        disabled_bg: str = "#E2E8F0",
        disabled_fg: str = "#94A3B8",
        font: tuple = ("Segoe UI", 9, "bold"),
        padx: int = 12,
        height: int = 28,
        radius: int = 8,
        state: str = tk.NORMAL,
    ):
        self._text = text
        self._command = command
        self._bg = bg
        self._hover_bg = hover_bg
        self._fg = fg
        self._disabled_bg = disabled_bg
        self._disabled_fg = disabled_fg
        self._font = font
        self._padx = padx
        self._height = height
        self._radius = radius
        self._state = state
        self._hovered = False

        parent_bg = parent.cget("bg")
        f_obj = tkfont.Font(font=font)
        width = max(56, f_obj.measure(text) + 2 * padx)

        super().__init__(
            parent,
            width=width,
            height=height,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
        )
        self._width = width
        self._draw()

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _draw(self, pressed: bool = False):
        self.delete("all")
        w, h, r = self._width, self._height, min(self._radius, self._height // 2)

        if self._state == tk.DISABLED:
            fill = self._disabled_bg
            text_color = self._disabled_fg
            self.configure(cursor="")
        else:
            fill = self._hover_bg if (self._hovered or pressed) else self._bg
            text_color = self._fg
            self.configure(cursor="hand2")

        # Vẽ hình chữ nhật bo tròn sắc nét bằng 4 góc tròn + 2 hình chữ nhật giao nhau
        self.create_oval(0, 0, 2 * r, 2 * r, fill=fill, outline=fill)
        self.create_oval(w - 2 * r, 0, w, 2 * r, fill=fill, outline=fill)
        self.create_oval(0, h - 2 * r, 2 * r, h, fill=fill, outline=fill)
        self.create_oval(w - 2 * r, h - 2 * r, w, h, fill=fill, outline=fill)
        self.create_rectangle(r, 0, w - r, h, fill=fill, outline=fill)
        self.create_rectangle(0, r, w, h - r, fill=fill, outline=fill)

        offset_y = 1 if pressed else 0
        self.create_text(
            w / 2,
            h / 2 + offset_y,
            text=self._text,
            fill=text_color,
            font=self._font,
        )

    def _on_enter(self, _event):
        if self._state != tk.DISABLED:
            self._hovered = True
            self._draw()

    def _on_leave(self, _event):
        self._hovered = False
        self._draw()

    def _on_press(self, _event):
        if self._state != tk.DISABLED:
            self._draw(pressed=True)

    def _on_release(self, event):
        if self._state != tk.DISABLED:
            inside = 0 <= event.x <= self._width and 0 <= event.y <= self._height
            self._draw(pressed=False)
            if inside and self._command:
                self._command()

    def config(self, **kwargs):
        redraw = False
        if "state" in kwargs:
            self._state = kwargs.pop("state")
            if self._state == tk.DISABLED:
                self._hovered = False
            redraw = True
        if "text" in kwargs:
            self._text = kwargs.pop("text")
            f_obj = tkfont.Font(font=self._font)
            new_w = max(self._width, f_obj.measure(self._text) + 2 * self._padx)
            if new_w != self._width:
                self._width = new_w
                super().configure(width=new_w)
            redraw = True
        if kwargs:
            super().configure(**kwargs)
        if redraw:
            self._draw()

    configure = config


class SortingVisualizerGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_APP_BG)

        # Bộ quản lý dữ liệu dùng chung cho cả 2 Tab
        self.data_manager = DataManager()

        # Trạng thái điều phối Tab 1 (Mô phỏng đơn + History Step Back)
        self.sort_generator = None
        self.after_id = None
        self.is_running = False
        self.is_paused = False
        self.is_finished = False
        self.delay_ms = DEFAULT_DELAY_MS
        self.comparisons = 0
        self.swaps = 0
        self.history: list[tuple] = []
        self.current_step = -1
        self.current_active_line: int | None = None

        # Trạng thái điều phối Tab 2 (So sánh 2 thuật toán)
        self.compare_after_id = None
        self.compare_running = False
        self.compare_paused = False
        self.compare_delay_ms = DEFAULT_DELAY_MS
        self.compare_gen_1 = None
        self.compare_gen_2 = None
        self.compare_done_1 = False
        self.compare_done_2 = False
        self.compare_bench_1 = None
        self.compare_bench_2 = None

        # Dựng giao diện 2 Tab
        self.setup_ui()

        # Khởi tạo mảng mặc định và đồng bộ cả 2 Tab
        self.generate_random_array()
        self.load_code_panel(self.algorithm_var.get())

    # =========================================================================
    # 1. XÂY DỰNG GIAO DIỆN 2 TAB (MÔ PHỎNG TRỰC QUAN & SO SÁNH 2 THUẬT TOÁN)
    # =========================================================================
    def _configure_styles(self):
        """Thiết lập giao diện sáng hiện đại (Flat Light) đồng bộ cho các widget ttk."""
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TNotebook", background=COLOR_APP_BG, borderwidth=0, tabmargins=(2, 2, 2, 0))
        style.configure(
            "TNotebook.Tab",
            background="#E2E8F0",
            foreground="#334155",
            font=("Segoe UI", 9, "bold"),
            padding=(16, 7),
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", COLOR_PANEL_BG), ("active", "#CBD5E1")],
            foreground=[("selected", "#1D4ED8"), ("active", "#0F172A")],
        )
        style.configure("TCombobox", padding=3, fieldbackground="#FFFFFF")
        style.configure(
            "Horizontal.TScale",
            background=COLOR_PANEL_BG,
            troughcolor="#CBD5E1",
        )

    def setup_ui(self):
        self._configure_styles()

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(6, 8))

        self.tab_single = tk.Frame(self.notebook, bg=COLOR_PANEL_BG)
        self.tab_compare = tk.Frame(self.notebook, bg=COLOR_PANEL_BG)

        self.notebook.add(self.tab_single, text="  Mô phỏng trực quan (5 Thuật toán)  ")
        self.notebook.add(self.tab_compare, text="  So sánh tốc độ 2 Thuật toán  ")
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self._setup_single_tab()
        self._setup_compare_tab()

    def _setup_single_tab(self):
        """Dựng giao diện Tab 1: Bảng điều khiển, Bộ đếm, Legend, Canvas và Code Panel."""
        control_frame = tk.LabelFrame(
            self.tab_single,
            text=" Bảng Điều Khiển ",
            font=("Segoe UI", 9, "bold"),
            fg="#0F172A",
            bg=COLOR_PANEL_BG,
            bd=1,
            relief=tk.GROOVE,
            padx=10,
            pady=5,
        )
        control_frame.pack(fill=tk.X, padx=10, pady=(8, 4))

        # --- Hàng 1: Chọn thuật toán & 5 nút điều hướng luồng chạy ---
        row1 = tk.Frame(control_frame, bg=COLOR_PANEL_BG)
        row1.pack(fill=tk.X, pady=3)

        tk.Label(row1, text="Thuật toán:", font=("Segoe UI", 9, "bold"), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 6)
        )

        self.algorithm_var = tk.StringVar(value="Bubble Sort")
        self.combo_algorithm = ttk.Combobox(
            row1,
            textvariable=self.algorithm_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=16,
            font=("Segoe UI", 9),
        )
        self.combo_algorithm.pack(side=tk.LEFT, padx=(0, 12))
        self.combo_algorithm.bind("<<ComboboxSelected>>", self.on_algorithm_change)

        tk.Label(row1, text="Chiều sắp xếp:", font=("Segoe UI", 9, "bold"), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        self.order_var = tk.StringVar(value=SORT_ORDERS[0])
        self.combo_order = ttk.Combobox(
            row1,
            textvariable=self.order_var,
            values=SORT_ORDERS,
            state="readonly",
            width=10,
            font=("Segoe UI", 9),
        )
        self.combo_order.pack(side=tk.LEFT, padx=(0, 12))
        self.combo_order.bind("<<ComboboxSelected>>", self.on_order_change)

        # 5 nút điều khiển bo góc hiện đại đặt bên phải
        self.btn_reset = RoundedButton(
            row1,
            text="Đặt lại",
            bg="#6B7280",
            hover_bg="#4B5563",
            padx=12,
            command=self.reset_array,
        )
        self.btn_reset.pack(side=tk.RIGHT, padx=(4, 0))

        self.btn_step_forward = RoundedButton(
            row1,
            text="Bước tới ▶",
            bg="#2563EB",
            hover_bg="#1D4ED8",
            padx=12,
            command=self.step_forward,
        )
        self.btn_step_forward.pack(side=tk.RIGHT, padx=4)

        self.btn_step_back = RoundedButton(
            row1,
            text="◀ Quay lùi",
            bg="#64748B",
            hover_bg="#475569",
            padx=12,
            state=tk.DISABLED,
            command=self.step_back,
        )
        self.btn_step_back.pack(side=tk.RIGHT, padx=4)

        self.btn_pause = RoundedButton(
            row1,
            text="Tạm dừng",
            bg="#F59E0B",
            hover_bg="#D97706",
            padx=12,
            state=tk.DISABLED,
            command=self.toggle_pause,
        )
        self.btn_pause.pack(side=tk.RIGHT, padx=4)

        self.btn_start = RoundedButton(
            row1,
            text="Bắt đầu",
            bg="#22C55E",
            hover_bg="#16A34A",
            padx=14,
            command=self.start_sort,
        )
        self.btn_start.pack(side=tk.RIGHT, padx=4)

        # --- Hàng 2: Khởi tạo mảng (Ngẫu nhiên/Phân phối), Nhập thủ công & Mở tệp ---
        row2 = tk.Frame(control_frame, bg=COLOR_PANEL_BG)
        row2.pack(fill=tk.X, pady=3)

        tk.Label(row2, text=f"n ({MIN_SIZE}-{MAX_SIZE}):", font=("Segoe UI", 9), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.entry_size = ttk.Entry(row2, width=5, font=("Segoe UI", 9))
        self.entry_size.insert(0, str(DEFAULT_SIZE))
        self.entry_size.pack(side=tk.LEFT, padx=(0, 6))

        self.distribution_var = tk.StringVar(value=DISTRIBUTION_MODES[0])
        self.combo_distribution = ttk.Combobox(
            row2,
            textvariable=self.distribution_var,
            values=DISTRIBUTION_MODES,
            state="readonly",
            width=12,
            font=("Segoe UI", 9),
        )
        self.combo_distribution.pack(side=tk.LEFT, padx=(0, 6))
        self.combo_distribution.bind(
            "<<ComboboxSelected>>", lambda e: self.generate_random_array()
        )

        self.allow_float_neg_var = tk.BooleanVar(value=False)
        self.chk_float_neg = tk.Checkbutton(
            row2,
            text="Số thực/Âm",
            variable=self.allow_float_neg_var,
            font=("Segoe UI", 9),
            bg=COLOR_PANEL_BG,
            activebackground=COLOR_PANEL_BG,
            fg="#1E293B",
            selectcolor="#FFFFFF",
            command=self.generate_random_array,
        )
        self.chk_float_neg.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_random = RoundedButton(
            row2,
            text="Tạo mảng",
            bg="#0EA5E9",
            hover_bg="#0284C7",
            padx=10,
            height=26,
            command=self.generate_random_array,
        )
        self.btn_random.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(row2, text="Thủ công:", font=("Segoe UI", 9), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.entry_manual = ttk.Entry(row2, font=("Segoe UI", 9))
        self.entry_manual.pack(side=tk.LEFT, padx=(0, 5), fill=tk.X, expand=True)

        self.btn_manual = RoundedButton(
            row2,
            text="Nhập",
            bg="#9333EA",
            hover_bg="#7E22CE",
            padx=10,
            height=26,
            command=self.load_manual_array,
        )
        self.btn_manual.pack(side=tk.LEFT, padx=(0, 5))

        self.btn_open_file = RoundedButton(
            row2,
            text="Mở tệp (.txt/.csv)",
            bg="#14B8A6",
            hover_bg="#0D9488",
            padx=10,
            height=26,
            command=self.load_array_from_file,
        )
        self.btn_open_file.pack(side=tk.LEFT)

        # --- Hàng 3: Thanh trượt tốc độ (1 - 1000 ms) & Bộ đếm bước lịch sử ---
        row3 = tk.Frame(control_frame, bg=COLOR_PANEL_BG)
        row3.pack(fill=tk.X, pady=(3, 1))

        tk.Label(
            row3,
            text=f"Tốc độ (Delay {MIN_DELAY_MS}–{MAX_DELAY_MS} ms):",
            font=("Segoe UI", 9),
            bg=COLOR_PANEL_BG,
            fg="#1E293B",
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Label(row3, text="Nhanh", font=("Segoe UI", 8, "italic"), bg=COLOR_PANEL_BG, fg=COLOR_MUTED_TEXT).pack(
            side=tk.LEFT, padx=(0, 4)
        )

        self.speed_var = tk.IntVar(value=DEFAULT_DELAY_MS)
        self.scale_speed = ttk.Scale(
            row3,
            from_=MIN_DELAY_MS,
            to=MAX_DELAY_MS,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            length=320,
            command=self.on_speed_change,
        )
        self.scale_speed.pack(side=tk.LEFT, padx=4)

        tk.Label(row3, text="Chậm", font=("Segoe UI", 8, "italic"), bg=COLOR_PANEL_BG, fg=COLOR_MUTED_TEXT).pack(
            side=tk.LEFT, padx=(4, 10)
        )

        self.lbl_speed_value = tk.Label(
            row3,
            text=f"{DEFAULT_DELAY_MS} ms",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#1D4ED8",
            width=8,
            anchor="w",
        )
        self.lbl_speed_value.pack(side=tk.LEFT)

        self.lbl_step_info = tk.Label(
            row3,
            text="Lịch sử bước: 0 / 0",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#1E293B",
        )
        self.lbl_step_info.pack(side=tk.RIGHT, padx=(10, 0))

        # --- Thanh thống kê bộ đếm thời gian thực ---
        stats_frame = tk.Frame(self.tab_single, bg=COLOR_STATS_BG, bd=1, relief=tk.GROOVE)
        stats_frame.pack(fill=tk.X, padx=10, pady=(2, 4))

        self.lbl_comparisons = tk.Label(
            stats_frame,
            text="So sánh (Comparisons): 0",
            font=("Segoe UI", 9, "bold"),
            fg="#1E40AF",
            bg=COLOR_STATS_BG,
            padx=10,
            pady=4,
        )
        self.lbl_comparisons.pack(side=tk.LEFT)

        tk.Label(stats_frame, text="|", bg=COLOR_STATS_BG, fg=COLOR_BORDER).pack(side=tk.LEFT)

        self.lbl_swaps = tk.Label(
            stats_frame,
            text="Hoán đổi / Gán (Swaps): 0",
            font=("Segoe UI", 9, "bold"),
            fg="#B91C1C",
            bg=COLOR_STATS_BG,
            padx=10,
            pady=4,
        )
        self.lbl_swaps.pack(side=tk.LEFT)

        self.lbl_status = tk.Label(
            stats_frame,
            text="Trạng thái: Sẵn sàng",
            font=("Segoe UI", 9, "italic"),
            fg="#334155",
            bg=COLOR_STATS_BG,
            padx=10,
            pady=4,
        )
        self.lbl_status.pack(side=tk.RIGHT)

        # --- Thanh chú giải màu sắc (Legend) khớp chính xác từng màu cột trên Canvas ---
        legend_frame = tk.Frame(self.tab_single, bg=COLOR_PANEL_BG)
        legend_frame.pack(fill=tk.X, padx=12, pady=(2, 4))

        legend_items = [
            ("Chưa xét", COLOR_DEFAULT),
            ("Đang so sánh", COLOR_COMPARING),
            ("Hoán đổi / Ghi đè", COLOR_SWAPPING),
            ("Nửa Trái (Merge)", COLOR_LEFT_HALF),
            ("Min / Nửa Phải", COLOR_RIGHT_HALF),
            ("Key (Insertion)", COLOR_KEY),
            ("Pivot (Quick)", COLOR_PIVOT),
            ("Đã sắp xếp", COLOR_SORTED),
        ]
        for label_text, color_hex in legend_items:
            item = tk.Frame(legend_frame, bg=COLOR_PANEL_BG)
            item.pack(side=tk.LEFT, padx=(0, 11))
            box = tk.Canvas(
                item,
                width=12,
                height=12,
                bg=color_hex,
                highlightthickness=1,
                highlightbackground="#334155",
            )
            box.pack(side=tk.LEFT, padx=(0, 4))
            tk.Label(item, text=label_text, font=("Segoe UI", 8), bg=COLOR_PANEL_BG, fg="#334155").pack(side=tk.LEFT)

        # --- Khu vực trung tâm: Trái = Canvas biểu đồ cột | Phải = Code Panel đồng bộ ---
        workspace = tk.Frame(self.tab_single, bg=COLOR_PANEL_BG)
        workspace.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 8))

        self.canvas = tk.Canvas(
            workspace,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg=COLOR_CANVAS_BG,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
        )
        self.canvas.pack(side=tk.LEFT, padx=(0, 8))

        code_frame = tk.LabelFrame(
            workspace,
            text=" Mã minh họa đồng bộ (Code Panel) ",
            font=("Segoe UI", 9, "bold"),
            fg="#0F172A",
            bg=COLOR_PANEL_BG,
            bd=1,
            relief=tk.GROOVE,
            padx=6,
            pady=5,
        )
        code_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Thanh chọn ngôn ngữ lập trình (Python / C++ / Java)
        code_toolbar = tk.Frame(code_frame, bg=COLOR_PANEL_BG)
        code_toolbar.pack(fill=tk.X, pady=(0, 4))

        tk.Label(
            code_toolbar,
            text="Ngôn ngữ hiển thị:",
            font=("Segoe UI", 8, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#334155",
        ).pack(side=tk.LEFT, padx=(2, 6))

        self.code_lang_var = tk.StringVar(value=CODE_LANGUAGES[0])
        self.combo_code_lang = ttk.Combobox(
            code_toolbar,
            textvariable=self.code_lang_var,
            values=CODE_LANGUAGES,
            state="readonly",
            width=10,
            font=("Segoe UI", 8, "bold"),
        )
        self.combo_code_lang.pack(side=tk.LEFT)
        self.combo_code_lang.bind("<<ComboboxSelected>>", self.on_code_lang_change)

        self.code_text = tk.Text(
            code_frame,
            width=50,
            height=15,
            bg=COLOR_CODE_BG,
            fg=COLOR_CODE_FG,
            font=("Consolas", 9),
            relief=tk.FLAT,
            padx=8,
            pady=8,
            spacing1=3,
            spacing3=3,
            wrap=tk.NONE,
            state=tk.DISABLED,
        )
        self.code_text.pack(fill=tk.BOTH, expand=True)

        # Cấu hình màu tô cú pháp (Syntax Highlighting chuẩn VS Code Dark+)
        self.code_text.tag_configure("active_line", background=COLOR_CODE_HIGHLIGHT)
        self.code_text.tag_configure("linenum", foreground=COLOR_CODE_LINENUM)
        self.code_text.tag_configure("kw_def", foreground=COLOR_CODE_DEF, font=("Consolas", 9, "bold"))
        self.code_text.tag_configure("keyword", foreground=COLOR_CODE_KEYWORD, font=("Consolas", 9, "bold"))
        self.code_text.tag_configure("func", foreground=COLOR_CODE_FUNC)
        self.code_text.tag_configure("number", foreground=COLOR_CODE_NUMBER)
        self.code_text.tag_configure("comment", foreground=COLOR_CODE_COMMENT, font=("Consolas", 9, "italic"))
        # Đảm bảo nền active_line nằm dưới màu chữ cú pháp để chữ vẫn rực rỡ khi sáng dòng
        self.code_text.tag_lower("active_line")

    def _setup_compare_tab(self):
        """Dựng giao diện Tab 2: So sánh trực tiếp 2 thuật toán trên cùng bản sao mảng gốc."""
        top_ctrl = tk.LabelFrame(
            self.tab_compare,
            text=" Thiết lập So sánh 2 Thuật toán (Cùng bộ dữ liệu gốc - Fair Benchmarking) ",
            font=("Segoe UI", 9, "bold"),
            fg="#0F172A",
            bg=COLOR_PANEL_BG,
            bd=1,
            relief=tk.GROOVE,
            padx=10,
            pady=5,
        )
        top_ctrl.pack(fill=tk.X, padx=10, pady=(8, 4))

        # --- Hàng 1 (Tab 2): Chọn 2 thuật toán, chiều & 3 nút điều khiển ---
        row1 = tk.Frame(top_ctrl, bg=COLOR_PANEL_BG)
        row1.pack(fill=tk.X, pady=3)

        tk.Label(row1, text="Thuật toán 1:", font=("Segoe UI", 9, "bold"), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        self.compare_algo_1_var = tk.StringVar(value="Bubble Sort")
        self.combo_compare_1 = ttk.Combobox(
            row1,
            textvariable=self.compare_algo_1_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=16,
            font=("Segoe UI", 9),
        )
        self.combo_compare_1.pack(side=tk.LEFT, padx=(0, 14))
        self.combo_compare_1.bind("<<ComboboxSelected>>", self.reset_compare_view)

        tk.Label(row1, text="Thuật toán 2:", font=("Segoe UI", 9, "bold"), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        self.compare_algo_2_var = tk.StringVar(value="Quick Sort")
        self.combo_compare_2 = ttk.Combobox(
            row1,
            textvariable=self.compare_algo_2_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=16,
            font=("Segoe UI", 9),
        )
        self.combo_compare_2.pack(side=tk.LEFT, padx=(0, 14))
        self.combo_compare_2.bind("<<ComboboxSelected>>", self.reset_compare_view)

        tk.Label(row1, text="Chiều sắp xếp:", font=("Segoe UI", 9, "bold"), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        self.compare_order_var = tk.StringVar(value=SORT_ORDERS[0])
        self.combo_compare_order = ttk.Combobox(
            row1,
            textvariable=self.compare_order_var,
            values=SORT_ORDERS,
            state="readonly",
            width=11,
            font=("Segoe UI", 9),
        )
        self.combo_compare_order.pack(side=tk.LEFT)
        self.combo_compare_order.bind("<<ComboboxSelected>>", self.reset_compare_view)

        self.btn_compare_reset = RoundedButton(
            row1,
            text="Đặt lại",
            bg="#6B7280",
            hover_bg="#4B5563",
            padx=12,
            command=self.reset_compare_view,
        )
        self.btn_compare_reset.pack(side=tk.RIGHT, padx=(4, 0))

        self.btn_compare_pause = RoundedButton(
            row1,
            text="Tạm dừng",
            bg="#F59E0B",
            hover_bg="#D97706",
            padx=12,
            state=tk.DISABLED,
            command=self.toggle_compare_pause,
        )
        self.btn_compare_pause.pack(side=tk.RIGHT, padx=4)

        self.btn_compare_start = RoundedButton(
            row1,
            text="Bắt đầu so sánh",
            bg="#22C55E",
            hover_bg="#16A34A",
            padx=14,
            command=self.start_compare,
        )
        self.btn_compare_start.pack(side=tk.RIGHT, padx=4)

        # --- Hàng 2 (Tab 2): Khởi tạo mảng, phân phối, nhập thủ công & mở tệp đồng bộ ---
        row2 = tk.Frame(top_ctrl, bg=COLOR_PANEL_BG)
        row2.pack(fill=tk.X, pady=3)

        tk.Label(row2, text=f"n ({MIN_SIZE}-{MAX_SIZE}):", font=("Segoe UI", 9), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.cmp_entry_size = ttk.Entry(row2, width=5, font=("Segoe UI", 9))
        self.cmp_entry_size.insert(0, str(DEFAULT_SIZE))
        self.cmp_entry_size.pack(side=tk.LEFT, padx=(0, 6))

        self.cmp_combo_distribution = ttk.Combobox(
            row2,
            textvariable=self.distribution_var,
            values=DISTRIBUTION_MODES,
            state="readonly",
            width=12,
            font=("Segoe UI", 9),
        )
        self.cmp_combo_distribution.pack(side=tk.LEFT, padx=(0, 6))
        self.cmp_combo_distribution.bind(
            "<<ComboboxSelected>>",
            lambda e: self.generate_random_array(self.cmp_entry_size),
        )

        self.cmp_chk_float_neg = tk.Checkbutton(
            row2,
            text="Số thực/Âm",
            variable=self.allow_float_neg_var,
            font=("Segoe UI", 9),
            bg=COLOR_PANEL_BG,
            activebackground=COLOR_PANEL_BG,
            fg="#1E293B",
            selectcolor="#FFFFFF",
            command=lambda: self.generate_random_array(self.cmp_entry_size),
        )
        self.cmp_chk_float_neg.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_cmp_random = RoundedButton(
            row2,
            text="Tạo mảng",
            bg="#0EA5E9",
            hover_bg="#0284C7",
            padx=10,
            height=26,
            command=lambda: self.generate_random_array(self.cmp_entry_size),
        )
        self.btn_cmp_random.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(row2, text="Thủ công:", font=("Segoe UI", 9), bg=COLOR_PANEL_BG, fg="#1E293B").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.cmp_entry_manual = ttk.Entry(row2, font=("Segoe UI", 9))
        self.cmp_entry_manual.pack(side=tk.LEFT, padx=(0, 5), fill=tk.X, expand=True)

        self.btn_cmp_manual = RoundedButton(
            row2,
            text="Nhập",
            bg="#9333EA",
            hover_bg="#7E22CE",
            padx=10,
            height=26,
            command=lambda: self.load_manual_array(self.cmp_entry_manual),
        )
        self.btn_cmp_manual.pack(side=tk.LEFT, padx=(0, 5))

        self.btn_cmp_open_file = RoundedButton(
            row2,
            text="Mở tệp (.txt/.csv)",
            bg="#14B8A6",
            hover_bg="#0D9488",
            padx=10,
            height=26,
            command=self.load_array_from_file,
        )
        self.btn_cmp_open_file.pack(side=tk.LEFT)

        # --- Hàng 3 (Tab 2): Thanh trượt tốc độ riêng thoáng rộng ---
        row3 = tk.Frame(top_ctrl, bg=COLOR_PANEL_BG)
        row3.pack(fill=tk.X, pady=(3, 1))

        tk.Label(
            row3,
            text=f"Tốc độ (Delay {MIN_DELAY_MS}–{MAX_DELAY_MS} ms):",
            font=("Segoe UI", 9),
            bg=COLOR_PANEL_BG,
            fg="#1E293B",
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Label(row3, text="Nhanh", font=("Segoe UI", 8, "italic"), bg=COLOR_PANEL_BG, fg=COLOR_MUTED_TEXT).pack(
            side=tk.LEFT, padx=(0, 4)
        )

        self.compare_speed_var = tk.IntVar(value=DEFAULT_DELAY_MS)
        self.scale_compare_speed = ttk.Scale(
            row3,
            from_=MIN_DELAY_MS,
            to=MAX_DELAY_MS,
            orient=tk.HORIZONTAL,
            variable=self.compare_speed_var,
            length=320,
            command=self.on_compare_speed_change,
        )
        self.scale_compare_speed.pack(side=tk.LEFT, padx=4)

        tk.Label(row3, text="Chậm", font=("Segoe UI", 8, "italic"), bg=COLOR_PANEL_BG, fg=COLOR_MUTED_TEXT).pack(
            side=tk.LEFT, padx=(4, 10)
        )

        self.lbl_compare_speed = tk.Label(
            row3,
            text=f"{DEFAULT_DELAY_MS} ms",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#1D4ED8",
            width=8,
            anchor="w",
        )
        self.lbl_compare_speed.pack(side=tk.LEFT)

        tk.Label(
            row3,
            text="Đo thời gian CPU thuần trên bản sao mảng gốc (deepcopy)",
            font=("Segoe UI", 8, "italic"),
            bg=COLOR_PANEL_BG,
            fg=COLOR_MUTED_TEXT,
        ).pack(side=tk.RIGHT)

        # --- Khu vực 2 Canvas song song ---
        dual_frame = tk.Frame(self.tab_compare, bg=COLOR_PANEL_BG)
        dual_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        # Khung Trái (Thuật toán 1)
        left_panel = tk.LabelFrame(
            dual_frame,
            text=" Biểu đồ Thuật toán 1 ",
            font=("Segoe UI", 9, "bold"),
            fg="#0F172A",
            bg=COLOR_PANEL_BG,
            bd=1,
            relief=tk.GROOVE,
            padx=6,
            pady=6,
        )
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        self.lbl_cmp_title_1 = tk.Label(
            left_panel,
            text="Bubble Sort",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#1E40AF",
        )
        self.lbl_cmp_title_1.pack(anchor="w")

        self.compare_canvas_1 = tk.Canvas(
            left_panel,
            width=COMPARE_CANVAS_WIDTH,
            height=COMPARE_CANVAS_HEIGHT,
            bg=COLOR_CANVAS_BG,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
        )
        self.compare_canvas_1.pack(pady=4)

        self.lbl_cmp_stats_1 = tk.Label(
            left_panel,
            text="So sánh: 0  |  Hoán đổi/Gán: 0  |  Thời gian CPU: -- ms",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#334155",
        )
        self.lbl_cmp_stats_1.pack(anchor="w", pady=(2, 0))

        # Khung Phải (Thuật toán 2)
        right_panel = tk.LabelFrame(
            dual_frame,
            text=" Biểu đồ Thuật toán 2 ",
            font=("Segoe UI", 9, "bold"),
            fg="#0F172A",
            bg=COLOR_PANEL_BG,
            bd=1,
            relief=tk.GROOVE,
            padx=6,
            pady=6,
        )
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0))

        self.lbl_cmp_title_2 = tk.Label(
            right_panel,
            text="Quick Sort",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#7E22CE",
        )
        self.lbl_cmp_title_2.pack(anchor="w")

        self.compare_canvas_2 = tk.Canvas(
            right_panel,
            width=COMPARE_CANVAS_WIDTH,
            height=COMPARE_CANVAS_HEIGHT,
            bg=COLOR_CANVAS_BG,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
        )
        self.compare_canvas_2.pack(pady=4)

        self.lbl_cmp_stats_2 = tk.Label(
            right_panel,
            text="So sánh: 0  |  Hoán đổi/Gán: 0  |  Thời gian CPU: -- ms",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_PANEL_BG,
            fg="#334155",
        )
        self.lbl_cmp_stats_2.pack(anchor="w", pady=(2, 0))

        # --- Bảng tổng kết đối chiếu tốc độ ---
        summary_frame = tk.Frame(self.tab_compare, bg=COLOR_SUMMARY_BG, bd=1, relief=tk.GROOVE)
        summary_frame.pack(fill=tk.X, padx=10, pady=(4, 8))

        self.lbl_compare_summary = tk.Label(
            summary_frame,
            text="Nhấn 'Bắt đầu so sánh' để đối chiếu tốc độ (time.perf_counter), số phép so sánh và số phép hoán đổi trên cùng bộ dữ liệu gốc.",
            font=("Segoe UI", 9, "bold"),
            fg="#1E40AF",
            bg=COLOR_SUMMARY_BG,
            padx=10,
            pady=6,
        )
        self.lbl_compare_summary.pack(anchor="w")

    # =========================================================================
    # 2. HÀM VẼ CỘT ĐỘNG DÙNG CHUNG (HỖ TRỢ SỐ THỰC VÀ SỐ ÂM CÓ TRỤC 0)
    # =========================================================================
    def _render_bars_on_canvas(
        self,
        canvas: tk.Canvas,
        width: int,
        height: int,
        arr: list[float],
        color_list: list[str] | None = None,
        active_line: int | None = None,
    ):
        """
        Vẽ biểu đồ cột động lên Canvas bất kỳ.
        - Hỗ trợ số thực (float) với định dạng nhãn gọn.
        - Tự động vẽ trục 0 (baseline) khi mảng chứa số âm.
        """
        canvas.delete("all")
        if not arr:
            return

        n = len(arr)
        min_val = min(arr)
        max_val = max(arr)
        has_negative = min_val < 0

        margin_x = 18
        margin_top = 26
        # Chừa thêm khoảng trống dưới cột âm để nhãn số không chồng lên mũi tên thao tác
        margin_bottom = 52 if has_negative else 38

        usable_width = width - (2 * margin_x)
        usable_height = height - margin_top - margin_bottom
        slot_width = usable_width / n
        spacing = max(1.0, min(5.0, slot_width * 0.16))

        if color_list is None:
            color_list = [COLOR_DEFAULT] * n

        font_size = 8 if n <= 25 else (7 if n <= 45 else 6)
        show_labels = (n <= 50) if width >= 700 else (n <= 30)

        if not has_negative:
            scale_max = max_val if max_val > 0 else 1.0
            y_zero = height - margin_bottom
            for i, val in enumerate(arr):
                x0 = margin_x + i * slot_width + (spacing / 2)
                x1 = margin_x + (i + 1) * slot_width - (spacing / 2)
                bar_h = (val / scale_max) * usable_height
                y0 = y_zero - max(bar_h, 3)

                canvas.create_rectangle(
                    x0, y0, x1, y_zero,
                    fill=color_list[i],
                    outline=COLOR_BAR_OUTLINE,
                    width=1,
                )
                if show_labels:
                    canvas.create_text(
                        (x0 + x1) / 2,
                        y0 - 9,
                        text=format_number(val),
                        font=("Segoe UI", font_size, "bold"),
                        fill=COLOR_TEXT,
                    )
        else:
            # Có số âm: tính trục 0 (y_zero) theo tỷ lệ khoảng [min_val, max_val]
            pos_span = max(max_val, 0.0)
            neg_span = abs(min(min_val, 0.0))
            total_span = (pos_span + neg_span) if (pos_span + neg_span) > 0 else 1.0

            y_zero = margin_top + (pos_span / total_span) * usable_height

            # Vẽ đường trục 0 nằm ngang
            canvas.create_line(
                margin_x - 6, y_zero, width - margin_x + 6, y_zero,
                fill=COLOR_ZERO_LINE,
                width=1,
                dash=(4, 2),
            )

            for i, val in enumerate(arr):
                x0 = margin_x + i * slot_width + (spacing / 2)
                x1 = margin_x + (i + 1) * slot_width - (spacing / 2)
                bar_h = (abs(val) / total_span) * usable_height

                if val >= 0:
                    y0 = y_zero - max(bar_h, 2 if val > 0 else 1)
                    y1 = y_zero
                    label_y = y0 - 9
                else:
                    y0 = y_zero
                    y1 = y_zero + max(bar_h, 2)
                    label_y = y1 + 9

                canvas.create_rectangle(
                    x0, y0, x1, y1,
                    fill=color_list[i],
                    outline=COLOR_BAR_OUTLINE,
                    width=1,
                )
                if show_labels:
                    canvas.create_text(
                        (x0 + x1) / 2,
                        label_y,
                        text=format_number(val),
                        font=("Segoe UI", font_size, "bold"),
                        fill=COLOR_TEXT,
                    )

        # Vẽ hiệu ứng mũi tên dưới chân cột khi có thao tác đổi / dịch / gán / chèn giá trị
        swap_indices = [i for i, c in enumerate(color_list) if c == COLOR_SWAPPING]
        key_indices = [i for i, c in enumerate(color_list) if c == COLOR_KEY]
        y_tip = height - 23
        y_base = height - 7

        if len(swap_indices) == 2:
            # 1. Hoán đổi 2 cột (Bubble / Selection / Quick): mũi tên 2 chiều chữ U màu Đỏ
            i1, i2 = swap_indices[0], swap_indices[1]
            cx1 = margin_x + (i1 + 0.5) * slot_width
            cx2 = margin_x + (i2 + 0.5) * slot_width
            canvas.create_line(
                cx1, y_tip,
                cx1, y_base,
                cx2, y_base,
                cx2, y_tip,
                fill="#C0392B",
                width=2,
                arrow=tk.BOTH,
                arrowshape=(7, 9, 3.5),
            )
            if abs(cx2 - cx1) >= 44:
                mid_x = (cx1 + cx2) / 2
                canvas.create_rectangle(
                    mid_x - 16, y_base - 6, mid_x + 16, y_base + 6,
                    fill=COLOR_CANVAS_BG,
                    outline="",
                )
                canvas.create_text(
                    mid_x, y_base, text="swap",
                    font=("Segoe UI", 7, "bold"), fill="#C0392B",
                )
        elif (
            len(swap_indices) == 1
            and len(key_indices) == 1
            and key_indices[0] + 1 == swap_indices[0]
        ):
            # 2. Dịch chuyển 1 chiều sang phải (Insertion Sort: arr[j] -> arr[j + 1])
            cx_from = margin_x + (key_indices[0] + 0.5) * slot_width
            cx_to = margin_x + (swap_indices[0] + 0.5) * slot_width
            canvas.create_line(
                cx_from, y_tip,
                cx_from, y_base,
                cx_to, y_base,
                cx_to, y_tip,
                fill="#C0392B",
                width=2,
                arrow=tk.LAST,
                arrowshape=(7, 9, 3.5),
            )
            if abs(cx_to - cx_from) >= 28:
                mid_x = (cx_from + cx_to) / 2
                canvas.create_rectangle(
                    mid_x - 13, y_base - 6, mid_x + 13, y_base + 6,
                    fill=COLOR_CANVAS_BG,
                    outline="",
                )
                canvas.create_text(
                    mid_x, y_base, text="dịch",
                    font=("Segoe UI", 7, "bold"), fill="#C0392B",
                )
        elif len(swap_indices) == 1:
            # 3. Ghi đè giá trị sau khi trộn (Merge Sort: arr[k] = ...)
            cx = margin_x + (swap_indices[0] + 0.5) * slot_width
            canvas.create_line(
                cx, y_base - 1, cx, y_tip - 1,
                fill="#C0392B",
                width=2,
                arrow=tk.LAST,
                arrowshape=(7, 9, 3.5),
            )
            canvas.create_text(
                cx + 16 if cx < width - 40 else cx - 16,
                y_base - 4,
                text="gán",
                font=("Segoe UI", 7, "bold"),
                fill="#C0392B",
            )
        elif len(swap_indices) == 0 and len(key_indices) == 1 and active_line == 8:
            # 4. Chèn khóa key vào vị trí mới (Insertion Sort: arr[j + 1] = key)
            cx = margin_x + (key_indices[0] + 0.5) * slot_width
            canvas.create_line(
                cx, y_base - 1, cx, y_tip - 1,
                fill=COLOR_KEY,
                width=2,
                arrow=tk.LAST,
                arrowshape=(7, 9, 3.5),
            )
            canvas.create_text(
                cx + 18 if cx < width - 44 else cx - 18,
                y_base - 4,
                text="chèn",
                font=("Segoe UI", 7, "bold"),
                fill=COLOR_KEY,
            )

        self.root.update_idletasks()

    def draw_bars(
        self,
        arr: list[float],
        color_list: list[str] | None = None,
        active_line: int | None = None,
    ):
        """Vẽ mảng lên Canvas chính ở Tab 1."""
        self._render_bars_on_canvas(
            self.canvas, CANVAS_WIDTH, CANVAS_HEIGHT, arr, color_list, active_line
        )

    # =========================================================================
    # 3. CODE PANEL ĐỒNG BỘ HIGHLIGHT TỪNG DÒNG
    # =========================================================================
    def on_code_lang_change(self, event=None):
        """Đổi ngôn ngữ mã minh họa (Python / C++ / Java) và giữ nguyên dòng đang sáng."""
        self.load_code_panel(self.algorithm_var.get())
        self.highlight_code_line(self.current_active_line)

    def load_code_panel(self, algo_name: str):
        """Nạp đoạn mã minh họa theo ngôn ngữ đang chọn và áp dụng tô màu cú pháp."""
        lang = self.code_lang_var.get() if hasattr(self, "code_lang_var") else "Python"
        lines = PSEUDOCODE_BY_LANG.get(lang, PSEUDOCODE_BY_LANG["Python"]).get(algo_name, [])
        self.code_text.config(state=tk.NORMAL)
        self.code_text.delete("1.0", tk.END)

        if lang == "Python":
            kw_control = r"\b(for|in|if|else|while|break|return|not|and|or)\b"
            kw_def_const = r"\b(def|True|False|None)\b"
            comment_marker = "#"
        else:
            kw_control = r"\b(for|if|else|while|break|return)\b"
            kw_def_const = r"\b(void|int|double|bool|boolean|true|false)\b"
            comment_marker = "//"

        func_pattern = r"\b([a-zA-Z_][a-zA-Z0-9_]*)(?=\()"
        num_pattern = r"\b\d+\b"

        for idx, line in enumerate(lines, start=1):
            prefix = f"{idx:2d} | "
            self.code_text.insert(tk.END, prefix, "linenum")
            code_start_col = len(prefix)
            self.code_text.insert(tk.END, line + "\n")

            comment_pos = line.find(comment_marker)
            code_part = line[:comment_pos] if comment_pos != -1 else line

            for m in re.finditer(func_pattern, code_part):
                self.code_text.tag_add(
                    "func",
                    f"{idx}.{code_start_col + m.start(1)}",
                    f"{idx}.{code_start_col + m.end(1)}",
                )
            for m in re.finditer(num_pattern, code_part):
                self.code_text.tag_add(
                    "number",
                    f"{idx}.{code_start_col + m.start()}",
                    f"{idx}.{code_start_col + m.end()}",
                )
            for m in re.finditer(kw_def_const, code_part):
                self.code_text.tag_add(
                    "kw_def",
                    f"{idx}.{code_start_col + m.start()}",
                    f"{idx}.{code_start_col + m.end()}",
                )
            for m in re.finditer(kw_control, code_part):
                self.code_text.tag_add(
                    "keyword",
                    f"{idx}.{code_start_col + m.start()}",
                    f"{idx}.{code_start_col + m.end()}",
                )
            if comment_pos != -1:
                self.code_text.tag_add(
                    "comment",
                    f"{idx}.{code_start_col + comment_pos}",
                    f"{idx}.end",
                )

        self.code_text.config(state=tk.DISABLED)

    def highlight_code_line(self, line_idx: int | None):
        """Tô sáng (highlight) đúng dòng lệnh đang thực thi (0-based index)."""
        self.current_active_line = line_idx
        self.code_text.config(state=tk.NORMAL)
        self.code_text.tag_remove("active_line", "1.0", tk.END)
        if line_idx is not None and line_idx >= 0:
            tk_line = line_idx + 1
            self.code_text.tag_add("active_line", f"{tk_line}.0", f"{tk_line}.end")
            self.code_text.see(f"{tk_line}.0")
        self.code_text.config(state=tk.DISABLED)

    # =========================================================================
    # 4. QUẢN LÝ DỮ LIỆU ĐẦU VÀO (TẠO MẢNG, NHẬP TAY, ĐỌC TỆP .TXT/.CSV)
    # =========================================================================
    def _sync_array_display(self, arr: list[float], status_msg: str):
        formatted = ", ".join(format_number(x) for x in arr)
        size_str = str(len(arr))

        for entry in (self.entry_size, getattr(self, "cmp_entry_size", None)):
            if entry is not None:
                entry.delete(0, tk.END)
                entry.insert(0, size_str)

        for entry in (self.entry_manual, getattr(self, "cmp_entry_manual", None)):
            if entry is not None:
                entry.delete(0, tk.END)
                entry.insert(0, formatted)

        self.lbl_status.config(text=status_msg)
        self.draw_bars(arr)
        self.reset_compare_view()

    def generate_random_array(self, size_entry=None):
        """Sinh mảng theo số lượng n, chế độ phân phối và tùy chọn số thực/số âm."""
        target_entry = size_entry if size_entry is not None else self.entry_size
        raw_n = target_entry.get().strip()
        mode = self.distribution_var.get()
        use_float_neg = self.allow_float_neg_var.get()
        try:
            n = int(raw_n)
            arr = self.data_manager.generate_array(
                n,
                mode=mode,
                allow_float=use_float_neg,
                allow_negative=use_float_neg,
            )
        except ValueError as err:
            messagebox.showwarning("Dữ liệu không hợp lệ", str(err))
            return

        self.stop_animation()
        self.update_counters(0, 0)
        self.highlight_code_line(None)

        self._sync_array_display(
            arr, f"Trạng thái: Đã tạo mảng '{mode}' ({len(arr)} phần tử)"
        )

    def load_manual_array(self, manual_entry=None):
        """Đọc dãy số người dùng nhập (hỗ trợ số thực & số âm) và vẽ cột."""
        target_entry = manual_entry if manual_entry is not None else self.entry_manual
        raw_text = target_entry.get()
        try:
            arr = self.data_manager.parse_manual_input(raw_text)
        except ValueError as err:
            messagebox.showwarning("Lỗi nhập mảng thủ công", str(err))
            return

        self.stop_animation()
        self.update_counters(0, 0)
        self.highlight_code_line(None)

        self._sync_array_display(
            arr, f"Trạng thái: Đã nạp mảng thủ công ({len(arr)} phần tử)"
        )

    def load_array_from_file(self):
        """Mở hộp thoại chọn tệp (.txt / .csv), kiểm tra hợp lệ và vẽ biểu đồ."""
        file_path = filedialog.askopenfilename(
            title="Chọn tệp dữ liệu mảng (.txt / .csv)",
            filetypes=[
                ("Tệp dữ liệu (*.txt;*.csv)", "*.txt *.csv"),
                ("Tất cả tệp (*.*)", "*.*"),
            ],
        )
        if not file_path:
            return

        try:
            arr = self.data_manager.load_from_file(file_path)
        except ValueError as err:
            messagebox.showerror("Lỗi đọc tệp dữ liệu", str(err))
            return

        self.stop_animation()
        self.update_counters(0, 0)
        self.highlight_code_line(None)

        self._sync_array_display(
            arr, f"Trạng thái: Đã nạp {len(arr)} phần tử từ tệp ngoài"
        )

    # =========================================================================
    # 5. ĐIỀU PHỐI MÔ PHỎNG TAB 1: HISTORY, STEP BACK, STEP FORWARD, PAUSE
    # =========================================================================
    def update_counters(self, comparisons: int, swaps: int):
        self.comparisons = comparisons
        self.swaps = swaps
        self.lbl_comparisons.config(text=f"So sánh (Comparisons): {comparisons}")
        self.lbl_swaps.config(text=f"Hoán đổi / Gán (Swaps): {swaps}")

    def _update_step_controls(self):
        total = len(self.history)
        shown = self.current_step + 1 if self.current_step >= 0 else 0
        self.lbl_step_info.config(text=f"Lịch sử bước: {shown} / {total}")
        self.btn_step_back.config(
            state=tk.NORMAL if self.current_step > 0 else tk.DISABLED
        )

    def _apply_snapshot(self, snapshot: tuple):
        """Hiển thị một bản chụp trạng thái (mảng, màu, bộ đếm, dòng code) lên giao diện."""
        arr, colors, comparisons, swaps, active_line = snapshot
        self.update_counters(comparisons, swaps)
        self.draw_bars(arr, colors, active_line)
        self.highlight_code_line(active_line)
        self._update_step_controls()

    def _ensure_generator_initialized(self):
        """Khởi tạo Generator và bản chụp trạng thái ban đầu (bước 0) nếu chưa có."""
        if self.sort_generator is None and not self.history:
            algo_name = self.algorithm_var.get()
            algo_func = ALGORITHMS[algo_name]
            descending = self.order_var.get() == "Giảm dần"
            arr_init = self.data_manager.reset_array()
            self.sort_generator = algo_func(arr_init, descending=descending)
            self.is_finished = False

            # Lưu trạng thái ban đầu (chỉ số 0) vào lịch sử để có thể quay lùi về lúc đầu
            init_colors = [COLOR_DEFAULT] * len(arr_init)
            self.history = [(list(arr_init), init_colors, 0, 0, 0)]
            self.current_step = 0
            self._update_step_controls()

    def on_order_change(self, event=None):
        """Khi đổi chiều Tăng dần / Giảm dần: dừng tiến trình cũ và đặt lại mảng gốc."""
        self.stop_animation()
        self.update_counters(0, 0)
        self.highlight_code_line(None)
        arr = self.data_manager.reset_array()
        self.draw_bars(arr)
        order_label = self.order_var.get()
        self.lbl_status.config(text=f"Trạng thái: Đã chuyển chiều sắp xếp ({order_label})")

    def on_speed_change(self, value):
        self.delay_ms = max(MIN_DELAY_MS, min(MAX_DELAY_MS, int(float(value))))
        self.lbl_speed_value.config(text=f"{self.delay_ms} ms")

    def on_algorithm_change(self, event=None):
        self.stop_animation()
        self.update_counters(0, 0)
        algo_name = self.algorithm_var.get()
        self.load_code_panel(algo_name)
        self.highlight_code_line(None)
        arr = self.data_manager.reset_array()
        self.draw_bars(arr)
        self.lbl_status.config(text=f"Trạng thái: Đã chọn thuật toán {algo_name}")

    def start_sort(self):
        if not self.data_manager.original_array:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu mảng để sắp xếp!")
            return

        if self.is_running and self.is_paused:
            self.toggle_pause()
            return

        if self.is_running:
            return

        # Nếu đã chạy xong toàn bộ lịch sử mà người dùng bấm Bắt đầu lại -> khởi chạy lại từ đầu
        if self.is_finished and self.current_step >= len(self.history) - 1:
            self.stop_animation()

        self._ensure_generator_initialized()
        self.is_running = True
        self.is_paused = False
        self.btn_start.config(state=tk.DISABLED)
        self.btn_pause.config(state=tk.NORMAL, text="Tạm dừng")
        algo_name = self.algorithm_var.get()
        self.lbl_status.config(text=f"Trạng thái: Đang chạy mô phỏng {algo_name}...")
        self.animate_step()

    def toggle_pause(self):
        if not self.is_running:
            return

        algo_name = self.algorithm_var.get()
        if not self.is_paused:
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.is_paused = True
            self.btn_pause.config(text="Tiếp tục")
            self.lbl_status.config(text=f"Trạng thái: Đã tạm dừng ({algo_name})")
        else:
            self.is_paused = False
            self.btn_pause.config(text="Tạm dừng")
            self.lbl_status.config(text=f"Trạng thái: Đang chạy mô phỏng {algo_name}...")
            self.animate_step()

    def step_back(self):
        """Quay lùi 1 bước (Step Back) bằng cách giảm con trỏ current_step trong history."""
        if self.current_step <= 0:
            return

        # Nếu đang chạy tự động -> chuyển sang tạm dừng trước khi lùi
        if self.is_running and not self.is_paused:
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.is_paused = True
            self.btn_pause.config(state=tk.NORMAL, text="Tiếp tục")
        elif not self.is_running:
            self.is_running = True
            self.is_paused = True
            self.btn_start.config(state=tk.DISABLED)
            self.btn_pause.config(state=tk.NORMAL, text="Tiếp tục")

        self.current_step -= 1
        self._apply_snapshot(self.history[self.current_step])
        algo_name = self.algorithm_var.get()
        self.lbl_status.config(
            text=f"Trạng thái: Đã quay lùi về bước {self.current_step + 1} ({algo_name})"
        )

    def step_forward(self):
        """Đi tới đúng 1 bước (Step Forward): đọc từ history nếu đã có, ngược lại gọi next()."""
        if not self.data_manager.original_array:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu mảng để sắp xếp!")
            return

        if self.is_finished and self.current_step >= len(self.history) - 1:
            return

        algo_name = self.algorithm_var.get()
        self._ensure_generator_initialized()

        if not self.is_running:
            self.is_running = True
            self.is_paused = True
            self.btn_start.config(state=tk.DISABLED)
            self.btn_pause.config(state=tk.NORMAL, text="Tiếp tục")
        elif not self.is_paused:
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.is_paused = True
            self.btn_pause.config(text="Tiếp tục")

        has_more = self.execute_single_step()
        if has_more:
            self.lbl_status.config(
                text=f"Trạng thái: Đang chạy từng bước ({algo_name})"
            )

    def execute_single_step(self) -> bool:
        """Tiến 1 bước trên history hoặc sinh bước kế tiếp từ Generator và lưu vào history."""
        # Trường hợp đang ở giữa lịch sử (sau khi người dùng đã Quay lùi) -> phát lại từ history
        if self.current_step < len(self.history) - 1:
            self.current_step += 1
            self._apply_snapshot(self.history[self.current_step])
            if self.is_finished and self.current_step == len(self.history) - 1:
                self._mark_finished()
                return False
            return True

        # Trường hợp ở cuối lịch sử -> gọi bước tiếp theo từ Generator
        if self.sort_generator is None:
            self._mark_finished()
            return False

        try:
            arr, colors, comparisons, swaps, active_line = next(self.sort_generator)
            snapshot = (list(arr), list(colors), comparisons, swaps, active_line)
            self.history.append(snapshot)
            self.current_step = len(self.history) - 1
            self._apply_snapshot(snapshot)
            return True
        except StopIteration:
            self.sort_generator = None
            self.is_finished = True
            self._mark_finished()
            return False

    def _mark_finished(self):
        algo_name = self.algorithm_var.get()
        self.is_running = False
        self.is_paused = False
        self.after_id = None
        self.btn_start.config(state=tk.NORMAL)
        self.btn_pause.config(state=tk.DISABLED, text="Tạm dừng")
        self._update_step_controls()
        self.lbl_status.config(
            text=f"Trạng thái: Đã sắp xếp hoàn tất ({algo_name})!"
        )

    def animate_step(self):
        if not self.is_running or self.is_paused:
            return

        has_more = self.execute_single_step()
        if has_more and self.is_running and not self.is_paused:
            self.after_id = self.root.after(self.delay_ms, self.animate_step)

    def reset_array(self):
        self.stop_animation()
        self.update_counters(0, 0)
        self.highlight_code_line(None)
        arr = self.data_manager.reset_array()
        self.draw_bars(arr)
        self.lbl_status.config(text="Trạng thái: Đã đặt lại mảng về trạng thái ban đầu")

    def stop_animation(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.is_running = False
        self.is_paused = False
        self.is_finished = False
        self.sort_generator = None
        self.history = []
        self.current_step = -1
        if hasattr(self, "btn_start"):
            self.btn_start.config(state=tk.NORMAL)
        if hasattr(self, "btn_pause"):
            self.btn_pause.config(state=tk.DISABLED, text="Tạm dừng")
        if hasattr(self, "btn_step_back"):
            self._update_step_controls()

    # =========================================================================
    # 6. ĐIỀU PHỐI TAB 2: SO SÁNH TỐC ĐỘ 2 THUẬT TOÁN (DEEPCOPY & PERF_COUNTER)
    # =========================================================================
    def on_tab_change(self, event=None):
        """Dừng hoạt ảnh ở tab ẩn và đồng bộ mảng gốc khi chuyển sang Tab So sánh."""
        current_tab = self.notebook.index(self.notebook.select())
        if current_tab == 1:
            if self.is_running and not self.is_paused:
                self.toggle_pause()
            if not self.compare_running:
                self.reset_compare_view()
        else:
            if self.compare_running and not self.compare_paused:
                self.toggle_compare_pause()

    def on_compare_speed_change(self, value):
        self.compare_delay_ms = max(MIN_DELAY_MS, min(MAX_DELAY_MS, int(float(value))))
        self.lbl_compare_speed.config(text=f"{self.compare_delay_ms} ms")

    def reset_compare_view(self, event=None):
        """Dừng cuộc đua (nếu có) và vẽ lại bản sao mảng gốc trên cả 2 Canvas so sánh."""
        if self.compare_after_id is not None:
            self.root.after_cancel(self.compare_after_id)
            self.compare_after_id = None

        self.compare_running = False
        self.compare_paused = False
        self.compare_gen_1 = None
        self.compare_gen_2 = None
        self.compare_done_1 = False
        self.compare_done_2 = False
        self.compare_bench_1 = None
        self.compare_bench_2 = None

        self.btn_compare_start.config(state=tk.NORMAL)
        self.btn_compare_pause.config(state=tk.DISABLED, text="Tạm dừng")

        algo_1 = self.compare_algo_1_var.get()
        algo_2 = self.compare_algo_2_var.get()
        self.lbl_cmp_title_1.config(text=f"Thuật toán 1: {algo_1}")
        self.lbl_cmp_title_2.config(text=f"Thuật toán 2: {algo_2}")
        self.lbl_cmp_stats_1.config(
            text="So sánh: 0  |  Hoán đổi/Gán: 0  |  Thời gian CPU: -- ms"
        )
        self.lbl_cmp_stats_2.config(
            text="So sánh: 0  |  Hoán đổi/Gán: 0  |  Thời gian CPU: -- ms"
        )

        base_arr = self.data_manager.get_original_copy()
        self._render_bars_on_canvas(
            self.compare_canvas_1,
            COMPARE_CANVAS_WIDTH,
            COMPARE_CANVAS_HEIGHT,
            base_arr,
        )
        self._render_bars_on_canvas(
            self.compare_canvas_2,
            COMPARE_CANVAS_WIDTH,
            COMPARE_CANVAS_HEIGHT,
            base_arr,
        )
        self.lbl_compare_summary.config(
            text=f"Sẵn sàng so sánh {algo_1} vs {algo_2} trên cùng mảng {len(base_arr)} phần tử."
        )

    def start_compare(self):
        """Khởi chạy song song 2 thuật toán trên 2 bản sao độc lập (deepcopy) và đo perf_counter()."""
        if not self.data_manager.original_array:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu mảng để so sánh!")
            return

        if self.compare_running and self.compare_paused:
            self.toggle_compare_pause()
            return

        self.reset_compare_view()

        algo_1 = self.compare_algo_1_var.get()
        algo_2 = self.compare_algo_2_var.get()
        descending = self.compare_order_var.get() == "Giảm dần"
        base_data = self.data_manager.get_original_copy()

        # Đo chính xác thời gian thực thi CPU thực tế bằng time.perf_counter() trên bản sao độc lập
        self.compare_bench_1 = benchmark_algorithm(algo_1, base_data, descending=descending)
        self.compare_bench_2 = benchmark_algorithm(algo_2, base_data, descending=descending)

        # Tạo 2 bản sao mảng độc lập (copy.deepcopy) cho mô phỏng trực quan song song
        arr_1 = copy.deepcopy(base_data)
        arr_2 = copy.deepcopy(base_data)

        self.compare_gen_1 = ALGORITHMS[algo_1](arr_1, descending=descending)
        self.compare_gen_2 = ALGORITHMS[algo_2](arr_2, descending=descending)
        self.compare_done_1 = False
        self.compare_done_2 = False
        self.compare_running = True
        self.compare_paused = False

        self.btn_compare_start.config(state=tk.DISABLED)
        self.btn_compare_pause.config(state=tk.NORMAL, text="Tạm dừng")
        self.lbl_compare_summary.config(
            text=f"Đang chạy so sánh song song: {algo_1} vs {algo_2} ({len(base_data)} phần tử)..."
        )
        self._animate_compare_step()

    def toggle_compare_pause(self):
        if not self.compare_running:
            return

        if not self.compare_paused:
            if self.compare_after_id is not None:
                self.root.after_cancel(self.compare_after_id)
                self.compare_after_id = None
            self.compare_paused = True
            self.btn_compare_pause.config(text="Tiếp tục")
        else:
            self.compare_paused = False
            self.btn_compare_pause.config(text="Tạm dừng")
            self._animate_compare_step()

    def _animate_compare_step(self):
        if not self.compare_running or self.compare_paused:
            return

        if not self.compare_done_1 and self.compare_gen_1 is not None:
            try:
                arr1, colors1, cmp1, swp1, line1 = next(self.compare_gen_1)
                self._render_bars_on_canvas(
                    self.compare_canvas_1,
                    COMPARE_CANVAS_WIDTH,
                    COMPARE_CANVAS_HEIGHT,
                    arr1,
                    colors1,
                    line1,
                )
                self.lbl_cmp_stats_1.config(
                    text=f"So sánh: {cmp1}  |  Hoán đổi/Gán: {swp1}  |  Thời gian CPU: đang chạy..."
                )
            except StopIteration:
                self.compare_done_1 = True
                b1 = self.compare_bench_1
                self.lbl_cmp_stats_1.config(
                    text=f"So sánh: {b1['comparisons']}  |  Hoán đổi/Gán: {b1['swaps']}  |  Thời gian CPU: {b1['time_ms']:.4f} ms"
                )

        if not self.compare_done_2 and self.compare_gen_2 is not None:
            try:
                arr2, colors2, cmp2, swp2, line2 = next(self.compare_gen_2)
                self._render_bars_on_canvas(
                    self.compare_canvas_2,
                    COMPARE_CANVAS_WIDTH,
                    COMPARE_CANVAS_HEIGHT,
                    arr2,
                    colors2,
                    line2,
                )
                self.lbl_cmp_stats_2.config(
                    text=f"So sánh: {cmp2}  |  Hoán đổi/Gán: {swp2}  |  Thời gian CPU: đang chạy..."
                )
            except StopIteration:
                self.compare_done_2 = True
                b2 = self.compare_bench_2
                self.lbl_cmp_stats_2.config(
                    text=f"So sánh: {b2['comparisons']}  |  Hoán đổi/Gán: {b2['swaps']}  |  Thời gian CPU: {b2['time_ms']:.4f} ms"
                )

        if self.compare_done_1 and self.compare_done_2:
            self.compare_running = False
            self.compare_paused = False
            self.compare_after_id = None
            self.btn_compare_start.config(state=tk.NORMAL)
            self.btn_compare_pause.config(state=tk.DISABLED, text="Tạm dừng")

            b1 = self.compare_bench_1
            b2 = self.compare_bench_2
            faster = (
                b1["algorithm"]
                if b1["time_ms"] < b2["time_ms"]
                else (b2["algorithm"] if b2["time_ms"] < b1["time_ms"] else "Ngang nhau")
            )
            self.lbl_compare_summary.config(
                text=(
                    f"Hoàn tất đối chiếu!  {b1['algorithm']}: {b1['time_ms']:.4f} ms ({b1['comparisons']} so sánh, {b1['swaps']} hoán đổi/gán)  "
                    f"VS  {b2['algorithm']}: {b2['time_ms']:.4f} ms ({b2['comparisons']} so sánh, {b2['swaps']} hoán đổi/gán)  "
                    f"-> Nhanh hơn: {faster}"
                )
            )
            return

        self.compare_after_id = self.root.after(
            self.compare_delay_ms, self._animate_compare_step
        )
