"""Biểu đồ cột của SortLab. Màu sự kiện do generator cung cấp chỉ dùng làm khóa."""

import tkinter as tk
from tkinter import font as tkfont

from config import (
    COLOR_COMPARING, COLOR_DEFAULT, COLOR_KEY, COLOR_LEFT_HALF, COLOR_MIN,
    COLOR_PIVOT, COLOR_RIGHT_HALF, COLOR_SORTED, COLOR_SWAPPING,
)
from data_manager import format_number
from sortlab_widgets import font, rounded


GRADIENTS = {
    COLOR_DEFAULT: ('#7895FF', '#4B68EA'),
    COLOR_COMPARING: ('#FFC852', '#F59E14'),
    COLOR_SWAPPING: ('#FD8C98', '#E54B66'),
    COLOR_KEY: ('#C396FF', '#9259DA'),
    COLOR_PIVOT: ('#C396FF', '#9259DA'),
    COLOR_LEFT_HALF: ('#59C9F5', '#168CC1'),
    COLOR_RIGHT_HALF: ('#FFA16B', '#ED6B32'),  # Cùng màu với mốc của Selection Sort
    COLOR_SORTED: ('#36CFAC', '#10B493'),
}


def legend(algorithm):
    items = [('Chưa xét', COLOR_DEFAULT), ('Đang so sánh', COLOR_COMPARING)]
    if algorithm == 'Merge Sort':
        items.extend([('Trái', COLOR_LEFT_HALF), ('Phải', COLOR_RIGHT_HALF), ('Ghi', COLOR_SWAPPING)])
    elif algorithm == 'Insertion Sort':
        items.extend([('Khóa', COLOR_KEY), ('Dịch', COLOR_SWAPPING)])
    else:
        items.append(('Hoán đổi', COLOR_SWAPPING))
        if algorithm == 'Selection Sort':
            items.append(('Mốc', COLOR_MIN))
        if algorithm == 'Quick Sort':
            items.append(('Chốt', COLOR_PIVOT))
    items.append(('Đã xếp', COLOR_SORTED))
    return items


def gradient(first, last):
    start = bytes.fromhex(first[1:])
    end = bytes.fromhex(last[1:])
    return ['#' + bytes(round(a+(b-a)*i/19) for a, b in zip(start, end)).hex()
            for i in range(20)]


SHADES = {key: gradient(*colors) for key, colors in GRADIENTS.items()}


class BarChart(tk.Canvas):
    def __init__(self, parent, theme):
        super().__init__(parent, bg=theme.card, bd=0, highlightthickness=0, width=1, height=1)
        self.theme = theme
        self.values = []
        self.images = {}
        self.face = tkfont.Font(font=font(14, True))
        self.small = tkfont.Font(font=font(12))
        self.bind('<Configure>', self._resize)
        self.bind('<Map>', lambda e: self._draw())

    def _resize(self, event):
        self.images.clear()
        self._draw()

    def show(self, values, colors, algorithm, line=None):
        if not colors or len(values) != len(self.values):
            self.images.clear()
        self.values, self.colors, self.algorithm, self.line = values, colors, algorithm, line
        if self.winfo_ismapped():
            self._draw()

    def _bar(self, x, baseline, width, height, color, negative):
        top = baseline if negative else baseline-height
        if width < 10 or height < 6:
            self.create_rectangle(x, top, x+width, top+height, fill=SHADES[color][10], outline='')
            return
        # Khi hoán đổi, dùng lại ảnh cột thay vì tạo lại từng dải màu ở mỗi bước.
        key = (width, height, color, negative)
        if key not in self.images:
            image = tk.PhotoImage(master=self, width=width, height=height)
            radius = min(6, width//3, height//2)
            shades = SHADES[color]
            for i, shade in enumerate(shades):
                a, b = max(radius, height*i//20), height*(i+1)//20
                if b > a:
                    if negative:
                        a, b = height-b, height-a
                    image.put(shade, to=(0, a, width, b))
            for row in range(radius):
                inset = round(radius - (radius**2 - (radius-row-0.5)**2)**0.5)
                y = height-1-row if negative else row
                image.put(shades[row*20//height], to=(inset, y, width-inset, y+1))
            self.images[key] = image
        self.create_image(x, top, anchor='nw', image=self.images[key])

    def _draw(self):
        self.delete('all')
        w, h = self.winfo_width(), self.winfo_height()
        if not self.values or w < 100 or h < 100:
            return
        t = self.theme
        low, high = min(0, min(self.values)), max(0, max(self.values))
        bottom = h - (102 if low else 84)
        top = 60 if not low and self.algorithm == 'Bubble Sort' else 32
        # Chuẩn hóa trước khi trừ để tránh tràn số với hai giá trị lớn trái dấu.
        scale = max(abs(low), high) or 1
        lo, hi = low/scale, high/scale
        if hi == lo:
            hi = 1
        span = max(1, bottom-top)/(hi-lo)
        zero = round(top+hi*span)
        left, right = 56, w-14
        slot = (right-left)/len(self.values)
        bar_width = max(2, min(78, round(slot*0.7)))
        center = lambda i: round(left+(i+0.5)*slot)
        for i in range(5):
            y = round(top + i*(bottom-top)/4)
            if abs(y-zero) < 17:
                continue
            tick = (hi-(hi-lo)*i/4)*scale
            self.create_text(left-9, y, text=f'{tick:.4g}', fill=t.muted, anchor='e', font=self.small)
            self.create_line(left, y, right, y, fill=t.edge, dash=(4, 5))
        self.create_text(left-9, zero, text='0', fill=t.muted, anchor='e', font=self.small)
        self.create_line(left, zero, right, zero, fill=t.muted if low else t.edge)

        comparing, swapping, keys = [], [], []
        tips = []
        for i, value in enumerate(self.values):
            color = self.colors[i] if self.colors else COLOR_DEFAULT
            if color == COLOR_COMPARING:
                comparing.append(i)
            elif color == COLOR_SWAPPING:
                swapping.append(i)
            elif color == COLOR_KEY:
                keys.append(i)
            x = center(i)
            height = max(2, round(abs(value)/scale*span))
            tip = zero+height if value < 0 else zero-height
            tips.append(tip)
            self._bar(x-bar_width//2, zero, bar_width, height, color, value < 0)
            ink = t.amber if color == COLOR_COMPARING else t.green if color == COLOR_SORTED else t.ink
            if slot >= 20:
                text = format_number(value)
                face = self.face if slot >= 32 else self.small
                if face.measure(text) <= slot-2:
                    self.create_text(x, tip+(13 if value < 0 else -13), text=text, font=face, fill=ink)
                self.create_text(x, bottom+32 if not low else bottom+50, text=i, font=self.small,
                                 fill=t.amber if color == COLOR_COMPARING else t.muted)

        if len(comparing) == 2 and self.algorithm == 'Bubble Sort' and slot >= 24 and low == 0:
            a, b = comparing
            x1, x2 = center(a), center(b)
            y = min(tips[a], tips[b])-44
            self.create_line(x1, tips[a]-25, x1, y, x2, y, x2, tips[b]-25,
                             fill='#EBA11B', width=2, arrow=tk.BOTH)
            mid = (x1+x2)/2
            rounded(self, mid-11, y-11, 22, 22, 6, t.warm, '#EBA11B')
            op = '>' if self.values[a] > self.values[b] else '<' if self.values[a] < self.values[b] else '='
            self.create_text(mid, y, text=op, fill=t.amber, font=self.face)
        elif swapping or (keys and self.line == 8):
            indices = keys + swapping
            shade = SHADES[COLOR_SWAPPING if swapping else COLOR_KEY][13]
            y = bottom+24 if low else bottom+5
            if len(indices) == 2:
                x1, x2 = map(center, indices)
                self.create_line(x1, y, x1, y+14, x2, y+14, x2, y, width=2, fill=shade,
                                 arrow=tk.BOTH if len(swapping) == 2 else tk.LAST)
            else:
                x = center(indices[0])
                self.create_line(x, y+15, x, y, width=2, fill=shade, arrow=tk.LAST)

        items = legend(self.algorithm)
        widths = [self.small.measure(name)+20 for name, _ in items]
        gap = min(34, (w-sum(widths))//len(items))
        x = (w-sum(widths)-gap*(len(items)-1))/2
        self.create_line(14, h-40, w-14, h-40, fill=t.edge)
        for (name, color), width in zip(items, widths):
            rounded(self, x, h-22, 11, 11, 3, SHADES[color][10])
            self.create_text(x+17, h-17, text=name, fill=t.muted, font=self.small, anchor='w')
            x += width+gap
