"""SortLab — giao diện Tkinter cho các generator sắp xếp."""

from dataclasses import dataclass
from pathlib import Path
import re
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Iterator

import config as cfg
from data_manager import DataManager, format_number
from sorting_algorithms import ALGORITHMS, benchmark_algorithm
from sortlab_chart import BarChart
from sortlab_widgets import Button, Card, Choice, DARK, LIGHT, Slider, font, label, rounded


@dataclass
class RaceLane:
    benchmark: dict
    steps: Iterator | None
    frame: tuple | None = None


def _is_final_step(algorithm, line):
    # Bubble Sort có thể kết thúc ngay tại dòng dừng sớm.
    return line == len(cfg.PSEUDOCODE[algorithm]) - 1 or (algorithm == 'Bubble Sort' and line == 7)


def explain(algorithm, descending, frame):
    """Diễn giải sự kiện hiện tại, không chạy trước generator khi xem lại lịch sử."""
    values, colors, _, _, line = frame
    if line is None:
        return 'Nhấn Bắt đầu để chạy tự động hoặc dùng nút bước tới để xem từng thao tác.'
    if line == len(cfg.PSEUDOCODE[algorithm])-1:
        return 'Đã sắp xếp xong. Kéo thanh lịch sử để xem lại các bước vừa thực hiện.'
    if algorithm == 'Bubble Sort':
        if line == 4:
            i = colors.index(cfg.COLOR_COMPARING)
            a, b = values[i:i+2]
            action = 'sẽ đổi chỗ' if (a < b if descending else a > b) else 'đã đúng thứ tự'
            return (f'So sánh hai vị trí {i} và {i+1}.\n'
                    f'Hai giá trị {format_number(a)} và {format_number(b)} {action}.')
        if line == 5:
            return 'Đã đổi chỗ hai phần tử liền kề để đưa chúng về đúng thứ tự.'
        return 'Không có lần đổi chỗ nào trong lượt này nên có thể dừng sớm.'
    if algorithm == 'Selection Sort':
        target = 'lớn nhất' if descending else 'nhỏ nhất'
        return {1: 'Đã đặt phần tử được chọn vào đúng vị trí.',
                2: f'Chọn phần tử đầu đoạn chưa xếp làm mốc {target} tạm thời.',
                4: f'So sánh cột vàng với mốc màu cam để tìm giá trị {target}.',
                5: f'Cập nhật mốc {target} tạm thời ở cột màu cam.',
                7: 'Đổi chỗ phần tử được chọn với phần tử đầu đoạn chưa xếp.'}[line]
    if algorithm == 'Insertion Sort':
        return {2: 'Lưu giá trị ở cột tím làm khóa cần chèn.',
                4: 'So sánh phần tử màu vàng với khóa đã lưu để tìm vị trí chèn.',
                5: 'Dịch phần tử sang phải một vị trí để dành chỗ cho khóa.',
                8: 'Đặt khóa vào vị trí phù hợp trong đoạn đã xếp.'}[line]
    if algorithm == 'Merge Sort':
        if line == 5:
            return ('Bắt đầu trộn hai nửa đã xếp.' if cfg.COLOR_LEFT_HALF in colors
                    else 'Đã trộn xong đoạn màu xanh lá.')
        return {2: 'Chia đoạn đang xét thành hai nửa: bên trái màu xanh, bên phải màu cam.',
                6: 'So sánh hai phần tử tiếp theo từ hai nửa đã xếp.',
                7: 'Ghi phần tử từ nửa trái vào mảng.',
                8: 'Ghi phần tử từ nửa phải vào mảng.',
                9: 'Ghi phần tử còn lại của nửa chưa hết vào mảng.'}[line]
    return {1: 'Đoạn chỉ còn một phần tử nên đã đúng vị trí.',
            2: 'Chọn phần tử cuối đoạn làm chốt (cột tím).',
            5: 'So sánh phần tử màu vàng với chốt màu tím.',
            6: 'Đổi chỗ để đưa phần tử vừa xét về phía trước chốt.',
            7: 'Đặt chốt vào vị trí cuối cùng giữa hai phần của đoạn.'}[line]


class SortingVisualizerGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title(cfg.WINDOW_TITLE)
        root.minsize(1040, 610)
        width = min(cfg.WINDOW_WIDTH, root.winfo_screenwidth()-48)
        height = min(cfg.WINDOW_HEIGHT, root.winfo_screenheight()-96)
        root.geometry(f'{width}x{height}')
        self.theme = LIGHT
        self.comparing = False
        self.expanded = False
        self.timer = None
        self.delay = cfg.DEFAULT_DELAY_MS
        self.data_manager = DataManager()
        self.size = tk.StringVar(root, str(cfg.DEFAULT_SIZE))
        self.distribution = tk.StringVar(root, cfg.DISTRIBUTION_MODES[0])
        self.float_neg = tk.BooleanVar(root, False)
        self.algorithm = tk.StringVar(root, 'Bubble Sort')
        self.order = tk.StringVar(root, cfg.SORT_ORDERS[0])
        self.language = tk.StringVar(root, cfg.CODE_LANGUAGES[0])
        self.racers = [tk.StringVar(root, name) for name in ('Bubble Sort', 'Quick Sort')]
        self.history = []
        self.lanes = []
        self._build()
        self.generate_random_array()

    def _build(self):
        t = self.theme
        self.root.configure(bg=t.page)
        self.page = tk.Frame(self.root, bg=t.page)
        self.page.pack(fill='both', expand=True)
        self._navigation()
        self._toolbar()
        self._controls()
        self.workspace = tk.Frame(self.page, bg=t.page)
        self.workspace.pack(fill='both', expand=True, padx=28)
        self._simulation_panel()
        self._comparison_panel()
        self._layout()

    def _navigation(self):
        t = self.theme
        nav = tk.Frame(self.page, bg=t.card, height=68)
        nav.pack(fill='x')
        nav.pack_propagate(False)
        tk.Frame(self.page, bg=t.edge, height=1).pack(fill='x')
        logo = tk.Canvas(nav, bg=t.card, width=40, height=40, highlightthickness=0)
        logo.pack(side='left', padx=(28, 10))
        rounded(logo, 1, 1, 38, 38, 11, '#4863EF')
        for i, fill in enumerate(('#BACCFF', '#E0E8FF', '#FFFFFF')):
            rounded(logo, 9+i*8, 20-i*5, 5, 10+i*5, 2, fill)
        label(nav, 'SortLab', t.ink, 25, True).pack(side='left', padx=(0, 30))
        tk.Frame(nav, bg=t.edge, width=1, height=28).pack(side='left', padx=(0, 22))
        self.tabs = []
        for compare, text, symbol in ((False, 'Mô phỏng', 'bars'), (True, 'So sánh', 'compare')):
            tab = tk.Frame(nav, bg=t.card)
            tab.pack(side='left', fill='y', padx=8)
            marker = tk.Frame(tab, height=3, bg=t.card)
            marker.pack(side='bottom', fill='x')
            button = Button(tab, text, lambda mode=compare: self.switch_tab(mode),
                            fg=t.muted, symbol=symbol, size=16)
            button.pack(expand=True)
            self.tabs.append((button, marker))
        Button(nav, '', self.toggle_theme, fg=t.muted, symbol='moon' if t == LIGHT else 'sun',
               width=42).pack(side='right', padx=(14, 28))
        tk.Frame(nav, bg=t.edge, width=1, height=26).pack(side='right')
        Button(nav, 'Hướng dẫn', self._help, fg=t.muted, symbol='help').pack(side='right', padx=14)

    def _toolbar(self):
        t = self.theme
        bar = tk.Frame(self.page, bg=t.page, height=84)
        bar.pack(fill='x', padx=28)
        self.title = tk.Frame(bar, bg=t.page)
        self.single_choice = Choice(self.title, self.algorithm, ALGORITHMS, self._change_algorithm,
                                    fg=t.ink, size=25, width=221, height=48)
        self.compare_title = label(self.title, 'So sánh', t.ink, 25, True)
        self.title_divider = tk.Frame(self.title, bg=t.edge, width=1, height=28)
        self.title_divider.pack(side='left', padx=8)
        Choice(self.title, self.order, cfg.SORT_ORDERS, self.reset_all,
               fg=t.muted, width=120, size=15).pack(side='left')

        data = tk.Frame(bar, bg=t.page)
        label(data, 'Số phần tử', t.muted, 14, True).pack(side='left', padx=(0, 8))
        size_box = Card(data, t.card, t.edge, 10)
        size_box.configure(width=56, height=40)
        size_box.pack(side='left', padx=(0, 10))
        self.entry_size = tk.Entry(size_box.body, textvariable=self.size, bg=t.card, fg=t.ink,
                                   insertbackground=t.ink, bd=0, justify='center', font=font(16, True))
        self.entry_size.pack(fill='both', expand=True)
        self.entry_size.bind('<Return>', lambda e: self.generate_random_array())
        Choice(data, self.distribution, cfg.DISTRIBUTION_MODES, self.generate_random_array,
               fg=t.ink, fill=t.card, edge=t.edge, width=147).pack(side='left')
        tk.Checkbutton(data, text='Số thực/âm', variable=self.float_neg, command=self.generate_random_array,
                       font=font(14), bg=t.page, fg=t.muted, activebackground=t.page, activeforeground=t.ink,
                       selectcolor=t.card, bd=0, highlightthickness=0).pack(side='left', padx=9)
        Button(data, 'Tạo mảng', self.generate_random_array, symbol='shuffle', fg=t.accent,
               fill=t.tint, edge=t.edge).pack(side='left')
        Button(data, 'Nhập mảng', self.open_manual, symbol='edit', fg=t.ink,
               fill=t.card, edge=t.edge).pack(side='left', padx=9)
        Button(data, 'Mở tệp', self.load_array_from_file, symbol='file', fg=t.ink,
               fill=t.card, edge=t.edge).pack(side='left')

        def arrange(event):
            # Chuyển hàng thay vì giấu ô nhập khi cửa sổ hẹp.
            wrap = event.width < 370 + data.winfo_reqwidth()
            bar.configure(height=108 if wrap else 84)
            self.title.place(x=0, y=26 if wrap else 42, anchor='w')
            data.place(relx=1, y=76 if wrap else 42, anchor='e')

        bar.bind('<Configure>', arrange)

    def _controls(self):
        t = self.theme
        card = Card(self.page, t.card, t.edge)
        card.configure(height=100)
        card.pack(side='bottom', fill='x', padx=28, pady=(18, 24))
        body = card.body
        self.reset_button = Button(body, '', self.reset_current, symbol='reset', fg=t.muted,
                                   width=46, height=46, edge=t.edge)
        self.reset_button.pack(side='left', padx=(16, 10))
        self.previous = Button(body, '', lambda: self.seek(self.position-1), symbol='back',
                               fg=t.ink, edge=t.edge, width=46, height=46)
        self.play = Button(body, 'Bắt đầu', self.toggle_play, fg='#FFFFFF', fill='#405FEB',
                           width=150, height=48, symbol='play', size=16)
        self.play.pack(side='left', padx=10)
        self.next = Button(body, '', self.step_forward, symbol='next', fg=t.ink,
                           edge=t.edge, width=46, height=46)
        tk.Frame(body, bg=t.edge, width=1, height=50).pack(side='left', padx=20)
        self.timeline = tk.Frame(body, bg=t.card)
        self.step_label = label(self.timeline, '', t.accent, 15, True)
        self.history_slider = Slider(self.timeline, t, 0, 0, 0, self.seek)
        self.history_slider.pack(side='bottom', fill='x', pady=(7, 0))
        label(self.timeline, 'Lịch sử bước', t.muted, 15, True).pack(side='left', padx=10)
        self.step_label.pack(side='right', padx=10)
        self.summary = label(body, '', t.ink, 14, True, justify='left', wraplength=380)
        self.divider = tk.Frame(body, bg=t.edge, width=1, height=50)
        self.divider.pack(side='left', padx=20)
        speed = tk.Frame(body, bg=t.card)
        speed.pack(side='left', fill='x', expand=True, padx=(0, 12))
        self.speed = Slider(speed, t, cfg.MIN_DELAY_MS, cfg.MAX_DELAY_MS, self.delay, self.set_delay)
        self.speed.pack(side='bottom', fill='x', pady=(7, 0))
        label(speed, 'Độ trễ mỗi bước', t.muted, 15, True).pack(side='left', padx=10)
        self.delay_label = label(speed, f'{self.delay} ms', t.accent, 15, True)
        self.delay_label.pack(side='right', padx=10)

    def _simulation_panel(self):
        t = self.theme
        self.simulation = tk.Frame(self.workspace, bg=t.page)
        # Kích thước do workspace quyết định, không phụ thuộc việc ẩn bảng mã.
        self.simulation.grid_propagate(False)
        self.simulation.rowconfigure(0, weight=1)
        self.simulation.columnconfigure(0, weight=7)
        chart = Card(self.simulation, t.card, t.edge)
        chart.grid(row=0, column=0, sticky='nsew')
        head = tk.Frame(chart.body, bg=t.card)
        head.pack(fill='x', padx=14, pady=(7, 11))
        label(head, 'Mảng dữ liệu', t.ink, 19, True).pack(side='left')
        self.status = label(head, '', t.accent, 13, True)
        self.status.pack(side='left', padx=14, ipadx=8, ipady=4)
        self.expand = Button(head, '', self.toggle_expand, fg=t.muted, symbol='expand', width=38)
        self.expand.pack(side='right')
        self.swaps = label(head, '', t.ink, 15, True)
        self.swaps.pack(side='right', padx=(7, 12))
        label(head, 'Đổi / gán', t.muted, 14).pack(side='right')
        tk.Frame(head, bg=t.edge, width=1, height=20).pack(side='right', padx=14)
        self.comparisons = label(head, '', t.ink, 15, True)
        self.comparisons.pack(side='right', padx=(7, 0))
        label(head, 'So sánh', t.muted, 14).pack(side='right')
        tk.Frame(chart.body, bg=t.edge, height=1).pack(fill='x')
        self.chart = BarChart(chart.body, t)
        self.chart.pack(fill='both', expand=True)
        self._code_panel()

    def _code_panel(self):
        self.code = Card(self.simulation, cfg.COLOR_CODE_BG, '#24334C')
        body = self.code.body
        head = tk.Frame(body, bg=body['bg'])
        head.pack(fill='x', padx=14, pady=(7, 11))
        label(head, '</>', '#9BACFF', 18, True).pack(side='left', padx=(0, 10))
        label(head, 'Mã minh họa', '#FFFFFF', 18, True).pack(side='left')
        Choice(head, self.language, cfg.CODE_LANGUAGES, self.load_code_panel,
               fg='#F3F6FF', fill='#202E47', edge='#394A67', width=115).pack(side='right')
        tk.Frame(body, bg='#2A3852', height=1).pack(fill='x')
        note = Card(body, '#202D46', '#32405B', 12)
        note.pack(side='bottom', fill='x', padx=10, pady=(5, 10))

        def fit_panel(event):
            compact = event.height < 370
            head.pack_configure(pady=2 if compact else (7, 11))
            note.configure(height=82 if compact else 101)
            note.pack_configure(pady=2 if compact else (5, 10))

        body.bind('<Configure>', fit_panel)
        label(note.body, 'Giải thích bước này', '#FFD17B', 15, True).pack(anchor='w', padx=12, pady=(5, 4))
        self.explanation = label(note.body, '', '#DEE7FA', 14, justify='left', anchor='w')
        self.explanation.pack(fill='x', padx=12)
        self.explanation.bind('<Configure>', lambda e: self.explanation.configure(wraplength=e.width))
        self.code_text = tk.Text(body, width=1, height=1, bg=body['bg'], fg=cfg.COLOR_CODE_FG,
                                 bd=0, highlightthickness=0, padx=10, pady=9, wrap='char',
                                 font=('Consolas', -14), state='disabled', cursor='arrow')
        self.code_text.pack(fill='both', expand=True)
        self.code_text.bind('<Configure>', lambda e: self._fit_code_size(e.width, e.height))
        self.code_text.tag_configure('active', background=cfg.COLOR_CODE_HIGHLIGHT)
        for tag, color in (('line', cfg.COLOR_CODE_LINENUM), ('def', cfg.COLOR_CODE_DEF),
                           ('keyword', cfg.COLOR_CODE_KEYWORD), ('func', cfg.COLOR_CODE_FUNC),
                           ('number', cfg.COLOR_CODE_NUMBER), ('comment', cfg.COLOR_CODE_COMMENT)):
            self.code_text.tag_configure(tag, foreground=color)
        self.load_code_panel()

    def _fit_code_size(self, width, height):
        size = 15 if width >= 470 else 14 if width >= 405 else 13
        lines = len(cfg.PSEUDOCODE[self.algorithm.get()])
        padding = 3 if height < 190 else 9
        spacing = max(0, min(6, ((height-2*padding)//lines - size-3)//2))
        self.code_text.configure(font=('Consolas', -size), spacing1=spacing, spacing3=spacing,
                                 pady=padding)

    def load_code_panel(self):
        lang = self.language.get()
        lines = cfg.PSEUDOCODE_BY_LANG[lang][self.algorithm.get()]
        text = self.code_text
        text.configure(state='normal')
        text.delete('1.0', 'end')
        comment = '#' if lang == 'Python' else '//'
        tokens = re.compile(rf'(?P<comment>{comment}.*)|(?P<keyword>\b(?:for|in|if|else|while|break|return|not|and|or)\b)'
                            r'|(?P<def>\b(?:def|True|False|None|void|int|double|bool|boolean|true|false)\b)'
                            r'|(?P<func>\b\w+(?=\())|(?P<number>\b\d+\b)')
        for number, line in enumerate(lines, 1):
            if number > 1:
                text.insert('end', '\n')
            text.insert('end', f'{number:2d}  ', 'line')
            text.insert('end', line)
            for match in tokens.finditer(line):
                text.tag_add(match.lastgroup, f'{number}.{match.start()+4}', f'{number}.{match.end()+4}')
        text.configure(state='disabled')
        self._fit_code_size(text.winfo_width(), text.winfo_height())
        text.yview_moveto(0)
        if self.history:
            self._highlight(self.history[self.position][-1])

    def _highlight(self, line):
        self.code_text.tag_remove('active', '1.0', 'end')
        if line is not None:
            start = f'{line+1}.0'
            self.code_text.tag_add('active', start, f'{line+2}.0')
            self.code_text.see(start)
        else:
            self.code_text.yview_moveto(0)

    def _comparison_panel(self):
        t = self.theme
        self.comparison = tk.Frame(self.workspace, bg=t.page)
        self.comparison.rowconfigure(0, weight=1)
        self.race_views = []
        for i, variable in enumerate(self.racers):
            self.comparison.columnconfigure(i, weight=1, uniform='lane')
            card = Card(self.comparison, t.card, t.edge)
            card.grid(row=0, column=i, sticky='nsew', padx=(0, 9) if i == 0 else (9, 0))
            head = tk.Frame(card.body, bg=t.card)
            head.pack(fill='x', padx=12, pady=6)
            Choice(head, variable, ALGORITHMS, self.reset_compare_view,
                   fg=t.ink, width=190, size=19).pack(side='left')
            time = label(head, '', t.accent, 15, True)
            time.pack(side='right', padx=12)
            tk.Frame(card.body, bg=t.edge, height=1).pack(fill='x')
            stats = label(card.body, '', t.muted, 15, True)
            stats.pack(pady=(12, 0))
            chart = BarChart(card.body, t)
            chart.pack(fill='both', expand=True)
            self.race_views.append((chart, stats, time))

    def _layout(self):
        t = self.theme
        for i, (button, marker) in enumerate(self.tabs):
            button.fg = t.accent if i == self.comparing else t.muted
            button.set()
            marker.configure(bg=t.accent if i == self.comparing else t.card)
        for widget in (self.simulation, self.comparison, self.single_choice, self.compare_title,
                       self.previous, self.next, self.timeline, self.summary):
            widget.pack_forget()
        if self.comparing:
            self.compare_title.pack(side='left', before=self.title_divider, padx=12)
            self.comparison.pack(fill='both', expand=True)
            self.summary.pack(side='left', before=self.divider, fill='x', expand=True)
        else:
            self.single_choice.pack(side='left', before=self.title_divider)
            self.simulation.pack(fill='both', expand=True)
            self.previous.pack(side='left', before=self.play)
            self.next.pack(side='left', after=self.play)
            self.timeline.pack(side='left', before=self.divider, fill='x', expand=True)
            self._layout_code()

    def _layout_code(self):
        self.expand.set(symbol='collapse' if self.expanded else 'expand')
        if self.expanded:
            self.code.grid_remove()
            self.simulation.columnconfigure(1, weight=0, minsize=0)
        else:
            self.simulation.columnconfigure(1, weight=3, minsize=150)
            self.code.grid(row=0, column=1, sticky='nsew', padx=(18, 0))

    def toggle_expand(self):
        self.expanded = not self.expanded
        self._layout_code()

    def toggle_theme(self):
        self.theme = DARK if self.theme == LIGHT else LIGHT
        self.page.destroy()
        self._build()
        self._show_step()
        self._show_race()
        self._play_state()

    def switch_tab(self, compare):
        if self.comparing == compare:
            return
        self._pause()
        self.comparing = compare
        self._layout()
        self._play_state()

    def _help(self):
        self._pause()
        messagebox.showinfo('Hướng dẫn SortLab',
            f'• Nhập số phần tử ({cfg.MIN_SIZE}–{cfg.MAX_SIZE}), chọn phân phối rồi nhấn Tạo mảng.\n\n'
            '• Nhập mảng: dùng dấu phẩy, chấm phẩy hoặc khoảng trắng. Dùng dấu chấm cho phần thập phân.\n\n'
            '• Mở tệp: chọn tệp .txt hoặc .csv chứa các số, không có tiêu đề.\n\n'
            '• Các nút bên dưới: đặt lại, lùi một bước, phát / tạm dừng, tiến một bước. Kéo lịch sử để xem lại. Độ trễ càng nhỏ, mô phỏng càng nhanh.\n\n'
            '• So sánh: chọn thuật toán trên mỗi biểu đồ. Cả hai dùng cùng mảng gốc. Thời gian đo không tính độ trễ hiển thị.',
            parent=self.root)

    def generate_random_array(self):
        try:
            raw = self.size.get().strip()
            if not raw.isdecimal():
                raise ValueError(f'Hãy nhập số nguyên từ {cfg.MIN_SIZE} đến {cfg.MAX_SIZE}.')
            mixed = self.float_neg.get()
            self.data_manager.generate_array(int(raw), self.distribution.get(),
                                             allow_float=mixed, allow_negative=mixed)
        except ValueError as error:
            messagebox.showwarning('Số phần tử không hợp lệ', str(error), parent=self.root)
            self.entry_size.focus_set()
            return
        self.reset_all()

    def open_manual(self):
        self._pause()
        t = self.theme
        dialog = tk.Toplevel(self.root, bg=t.card)
        dialog.title('Nhập mảng')
        dialog.transient(self.root)
        dialog.geometry(f'560x300+{self.root.winfo_rootx()+(self.root.winfo_width()-560)//2}'
                        f'+{self.root.winfo_rooty()+(self.root.winfo_height()-300)//2}')
        dialog.minsize(540, 300)
        label(dialog, 'Nhập mảng', t.ink, 21, True).pack(anchor='w', padx=22, pady=(18, 6))
        label(dialog, f'{cfg.MIN_SIZE}–{cfg.MAX_SIZE} số, cách nhau bằng dấu phẩy, chấm phẩy hoặc khoảng trắng.',
              t.muted, 14).pack(anchor='w', padx=22)
        label(dialog, 'Ví dụ: 12.5, -8, 0, 34, 7', t.muted, 14).pack(anchor='w', padx=22, pady=(3, 10))
        entry = tk.Text(dialog, height=4, width=1, bg=t.page, fg=t.ink, insertbackground=t.ink,
                        font=font(16), relief='flat', padx=10, pady=8, wrap='word', undo=True)
        entry.pack(fill='both', expand=True, padx=22)
        entry.insert('1.0', ', '.join(str(int(v)) if v.is_integer() else str(v)
                                      for v in self.data_manager.original_array))
        entry.tag_add('sel', '1.0', 'end-1c')

        def submit(event=None):
            try:
                self.data_manager.parse_manual_input(entry.get('1.0', 'end-1c'))
            except ValueError as error:
                messagebox.showwarning('Mảng không hợp lệ', str(error), parent=dialog)
                return 'break'
            dialog.destroy()
            self.reset_all()
            return 'break'

        Button(dialog, 'Áp dụng', submit, fg='white', fill='#405FEB').pack(side='right', padx=22, pady=16)
        Button(dialog, 'Hủy', dialog.destroy, fg=t.muted, edge=t.edge).pack(side='right')
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        entry.bind('<Control-Return>', submit)
        dialog.grab_set()
        entry.focus_set()

    def load_array_from_file(self):
        self._pause()
        path = filedialog.askopenfilename(parent=self.root, title='Chọn tệp dữ liệu mảng',
                                          filetypes=[('Dữ liệu TXT / CSV', '*.txt *.csv'),
                                                     ('Tất cả tệp', '*.*')])
        if not path:
            return
        try:
            self.data_manager.load_from_file(path)
        except ValueError as error:
            messagebox.showerror('Không đọc được ' + Path(path).name, str(error), parent=self.root)
            return
        self.reset_all()

    def _change_algorithm(self):
        self.reset_current()
        self.load_code_panel()

    def reset_all(self):
        self.size.set(str(len(self.data_manager.original_array)))
        self._reset_simulation()
        self.reset_compare_view()

    def reset_current(self):
        if self.comparing:
            self.reset_compare_view()
        else:
            self._reset_simulation()

    def _reset_simulation(self):
        self._pause()
        self.history = [(self.data_manager.original_array, None, 0, 0, None)]
        self.position = 0
        self.generator = None
        self.finished = False
        self._show_step()
        self._play_state()

    def reset_compare_view(self):
        self._pause()
        self.lanes.clear()
        self._show_race()
        self._play_state()

    def set_delay(self, value):
        self.delay = value
        self.delay_label.configure(text=f'{value} ms')
        self.speed.set(value)

    def _show_step(self):
        frame = self.history[self.position]
        values, colors, comparisons, swaps, line = frame
        self.chart.show(values, colors, self.algorithm.get(), line)
        self.comparisons.configure(text=comparisons)
        self.swaps.configure(text=swaps)
        self._highlight(line)
        self.explanation.configure(text=explain(self.algorithm.get(), self.order.get() == 'Giảm dần', frame))
        last = len(self.history)-1
        self.history_slider.set(self.position, last)
        self.step_label.configure(text=f'{self.position} / {last}')
        self.previous.set(enabled=self.position > 0)
        self.next.set(enabled=not (self.finished and self.position == last))

    def _play_state(self):
        t = self.theme
        if self.comparing:
            started = bool(self.lanes)
            done = started and all(lane.steps is None for lane in self.lanes)
        else:
            started = len(self.history) > 1
            done = self.finished and self.position == len(self.history)-1
        if self.timer is not None:
            self.play.set('Tạm dừng', 'pause')
            status = 'Đang chạy'
        elif done:
            self.play.set('Chạy lại', 'play')
            status = 'Hoàn tất'
        elif started:
            self.play.set('Tiếp tục', 'play')
            status = 'Tạm dừng'
        else:
            self.play.set('Bắt đầu', 'play')
            status = 'Sẵn sàng'
        if self.comparing:
            if not done:
                self.summary.configure(text=f'{status}   ·   Cùng mảng {len(self.data_manager.original_array)} phần tử')
        else:
            paused = status == 'Tạm dừng'
            self.status.configure(text=status, fg=t.amber if paused else t.accent,
                                  bg=t.warm if paused else t.tint)

    def _pause(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
            self._play_state()

    def toggle_play(self):
        if self.timer is not None:
            self._pause()
            return
        if self.comparing:
            if not self.lanes or all(lane.steps is None for lane in self.lanes):
                self._start_race()
        elif self.finished and self.position == len(self.history)-1:
            self._reset_simulation()
        self._tick()
        self._play_state()

    def _tick(self):
        self.timer = None
        more = self._advance_race() if self.comparing else self._advance()
        if more:
            self.timer = self.root.after(self.delay, self._tick)
        else:
            self._play_state()

    def seek(self, index):
        self._pause()
        self.position = index
        self._show_step()
        self._play_state()

    def step_forward(self):
        self._pause()
        self._advance()
        self._play_state()

    def _advance(self):
        if self.position == len(self.history)-1:
            if self.finished:
                return False
            name = self.algorithm.get()
            if self.generator is None:
                self.generator = ALGORITHMS[name](
                    self.data_manager.reset_array(), descending=self.order.get() == 'Giảm dần')
            values, colors, comparisons, swaps, line = next(self.generator)
            self.history.append((values.copy(), colors, comparisons, swaps, line))
            if _is_final_step(name, line):
                self.finished = True
                self.generator = None
        self.position += 1
        self._show_step()
        return not (self.finished and self.position == len(self.history)-1)

    def _start_race(self):
        self.lanes.clear()
        descending = self.order.get() == 'Giảm dần'
        for choice in self.racers:
            name = choice.get()
            benchmark = benchmark_algorithm(name, self.data_manager.original_array, descending=descending)
            steps = ALGORITHMS[name](self.data_manager.get_original_copy(), descending=descending)
            self.lanes.append(RaceLane(benchmark, steps))

    def _advance_race(self):
        for lane in self.lanes:
            if lane.steps is not None:
                lane.frame = next(lane.steps)
                if _is_final_step(lane.benchmark['algorithm'], lane.frame[-1]):
                    lane.steps = None
        self._show_race()
        return any(lane.steps is not None for lane in self.lanes)

    def _show_race(self):
        for i, (chart, stats, timing) in enumerate(self.race_views):
            if self.lanes:
                lane = self.lanes[i]
                values, colors, comparisons, swaps, line = lane.frame
                elapsed = f"{lane.benchmark['time_ms']:.4f} ms" if lane.steps is None else '— ms'
            else:
                values, colors, comparisons, swaps, line = self.data_manager.original_array, None, 0, 0, None
                elapsed = '— ms'
            chart.show(values, colors, self.racers[i].get(), line)
            stats.configure(text=f'So sánh   {comparisons}       |       Đổi / gán   {swaps}')
            timing.configure(text=elapsed)
        if self.lanes and all(lane.steps is None for lane in self.lanes):
            a, b = (lane.benchmark for lane in self.lanes)
            if a['algorithm'] == b['algorithm']:
                result = 'Cùng thuật toán'
            elif a['time_ms'] == b['time_ms']:
                result = 'Hai bên bằng nhau'
            else:
                faster = a if a['time_ms'] < b['time_ms'] else b
                result = f"Nhanh hơn: {faster['algorithm']}"
            self.summary.configure(text=f'Hoàn tất   ·   {result}')
