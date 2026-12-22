"""Thành phần Tkinter dùng chung cho hai chế độ của SortLab."""

from dataclasses import dataclass
import tkinter as tk
from tkinter import font as tkfont


@dataclass(frozen=True)
class Theme:
    page: str = '#F3F6FC'
    card: str = '#FFFFFF'
    ink: str = '#14223E'
    muted: str = '#586B86'
    edge: str = '#DDE5F0'
    accent: str = '#405FEB'
    tint: str = '#E8EDFF'
    amber: str = '#9B5800'
    warm: str = '#FFF2D6'
    green: str = '#00836C'


LIGHT = Theme()
DARK = Theme('#0C1323', '#18243B', '#EFF4FF', '#B3C1D9', '#33435E',
             '#9BACFF', '#263962', '#FFD07B', '#443824', '#63E0C4')


def font(size=15, bold=False):
    return ('Segoe UI', -size, 'bold' if bold else 'normal')


def label(parent, text, color, size=15, bold=False, **options):
    return tk.Label(parent, text=text, fg=color, bg=parent['bg'], font=font(size, bold),
                    padx=0, pady=0, bd=0, **options)


def rounded(canvas, x, y, w, h, radius, fill, edge=''):
    r = min(radius * 1.7, w / 2, h / 2)
    canvas.create_polygon(x+r, y, x+w-r, y, x+w, y, x+w, y+r,
                          x+w, y+h-r, x+w, y+h, x+w-r, y+h, x+r, y+h,
                          x, y+h, x, y+h-r, x, y+r, x, y,
                          smooth=True, fill=fill, outline=edge)


class Card(tk.Canvas):
    def __init__(self, parent, fill, edge, radius=16, **options):
        super().__init__(parent, bg=parent['bg'], highlightthickness=0, bd=0,
                         width=1, height=1, **options)
        self.body = tk.Frame(self, bg=fill)
        self.body.place(x=radius//2, y=radius//2, relwidth=1, relheight=1,
                        width=-radius, height=-radius)

        def resize(event):
            self.delete('all')
            rounded(self, 1, 1, event.width-2, event.height-2, radius, fill, edge)

        self.bind('<Configure>', resize)


def icon(canvas, name, x, y, color):
    def line(*coords):
        canvas.create_line(*(n + (x if i % 2 == 0 else y) for i, n in enumerate(coords)),
                           width=2, fill=color, capstyle='round', joinstyle='round')

    if name in ('play', 'next', 'back'):
        d = -1 if name == 'back' else 1
        canvas.create_polygon(x-6*d, y-7, x+5*d, y, x-6*d, y+7, fill=color)
        if name != 'play':
            line(6*d, -6, 6*d, 6)
    elif name == 'pause':
        for dx in (-4, 2):
            canvas.create_rectangle(x+dx, y-6, x+dx+3, y+6, fill=color, outline='')
    elif name == 'reset':
        canvas.create_arc(x-7, y-7, x+7, y+7, start=-134, extent=280,
                          style='arc', outline=color, width=2)
        line(-7, -8, -7, -3, -2, -3)
    elif name == 'shuffle':
        line(-8, 5, -5, 5, 4, -5, 8, -5)
        line(-8, -5, -5, -5, -3, -3)
        line(3, 3, 5, 5, 8, 5)
        for dy in (-5, 5):
            line(6, dy-2, 8, dy, 6, dy+2)
    elif name == 'file':
        line(-8, 0, -8, -6, -2, -6, 0, -4, 7, -4, 7, 0)
        line(-8, 0, 9, 0, 7, 6, -6, 6, -8, 0)
    elif name == 'edit':
        line(-7, 7, -6, 2, 4, -8, 8, -4, -2, 6, -7, 7)
        line(2, -6, 6, -2)
    elif name == 'bars':
        for dx, top in ((-6, 0), (0, -7), (6, -3)):
            canvas.create_rectangle(x+dx-1, y+top, x+dx+1, y+6, fill=color, outline=color)
    elif name == 'compare':
        for dx in (-8, 2):
            rounded(canvas, x+dx, y-7, 6, 14, 2, '', color)
    elif name in ('expand', 'collapse'):
        a, b = (7, 2) if name == 'expand' else (2, 7)
        for i in (-1, 1):
            for j in (-1, 1):
                line(i*a, j*b, i*a, j*a, i*b, j*a)
    elif name == 'moon':
        canvas.create_oval(x-8, y-8, x+8, y+8, fill=color, outline='')
        canvas.create_oval(x-3, y-10, x+10, y+3, fill=canvas['bg'], outline='')
    elif name == 'sun':
        canvas.create_oval(x-4, y-4, x+4, y+4, outline=color, width=2)
        for dx, dy in ((1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7)):
            for d in (-1, 1):
                line(dx*d*7, dy*d*7, dx*d*9, dy*d*9)
    elif name == 'help':
        canvas.create_oval(x-9, y-9, x+9, y+9, outline=color, width=2)
        canvas.create_text(x, y, text='?', fill=color, font=font(14, True))


class Button(tk.Canvas):
    def __init__(self, parent, text, command, *, fg, fill=None, edge='', symbol='',
                 width=None, height=40, size=14, bold=True, dropdown=False):
        self.text = text
        self.command = command
        self.symbol = symbol
        self.fill = fill or parent['bg']
        self.fg = fg
        self.edge = edge
        self.dropdown = dropdown
        self.enabled = True
        self.hover = False
        self.face = tkfont.Font(font=font(size, bold))
        self.h = height
        self.w = width or self.face.measure(text) + 26 + 24*bool(symbol) + 18*dropdown
        super().__init__(parent, width=self.w, height=self.h, bd=0, highlightthickness=0,
                         bg=parent['bg'], cursor='hand2', takefocus=True)
        self.bind('<Enter>', lambda e: self._hover(True))
        self.bind('<Leave>', lambda e: self._hover(False))
        self.bind('<FocusIn>', lambda e: self._draw())
        self.bind('<FocusOut>', lambda e: self._draw())
        self.bind('<ButtonRelease-1>', self._release)
        self.bind('<space>', lambda e: self.invoke())
        self.bind('<Return>', lambda e: self.invoke())
        self._draw()

    def _hover(self, value):
        self.hover = value
        self._draw()

    def _release(self, event):
        if 0 <= event.x < self.w and 0 <= event.y < self.h:
            self.invoke()

    def invoke(self):
        if self.enabled:
            self.command()

    def set(self, text=None, symbol=None, enabled=True):
        if text is not None:
            self.text = text
        if symbol is not None:
            self.symbol = symbol
        self.enabled = enabled
        self.configure(cursor='hand2' if enabled else '', takefocus=enabled)
        self._draw()

    def _draw(self):
        self.delete('all')
        color = self.fg if self.enabled else '#94A3B8'
        edge = '#849AFF' if self.enabled and (self.hover or self.focus_get() == self) else self.edge
        rounded(self, 1, 1, self.w-2, self.h-2, 10, self.fill, edge)
        x, y = self.w/2, self.h/2
        if self.symbol:
            icon(self, self.symbol, x - (self.face.measure(self.text)/2+7 if self.text else 0), y, color)
            x += 12
        if self.dropdown:
            x -= 10
            self.create_line(self.w-23, y-2, self.w-18, y+3, self.w-13, y-2,
                             width=2, fill=color, joinstyle='round')
        self.create_text(x, y, text=self.text, font=self.face, fill=color)


class Choice(Button):
    def __init__(self, parent, variable, choices, command, **options):
        super().__init__(parent, variable.get(), self._open, dropdown=True, **options)
        self.menu = tk.Menu(self, tearoff=False, font=font(), bg=self.fill, fg=self.fg,
                            activebackground='#405FEB', activeforeground='white')

        for value in choices:
            self.menu.add_radiobutton(label=value, variable=variable, value=value,
                                      command=lambda v=value: self._selected(v, command))

    def _selected(self, value, command):
        self.set(text=value)
        command()

    def _open(self):
        self.menu.tk_popup(self.winfo_rootx(), self.winfo_rooty()+self.h)


class Slider(tk.Canvas):
    """Chỉ gọi lệnh khi người dùng kéo hoặc bấm phím, không gọi khi cập nhật từ mô phỏng."""
    def __init__(self, parent, theme, low, high, value, command):
        super().__init__(parent, bg=parent['bg'], height=24, width=1, bd=0,
                         highlightthickness=0, takefocus=True, cursor='hand2')
        self.theme = theme
        self.low, self.high, self.value = low, high, value
        self.command = command
        self.bind('<Configure>', lambda e: self._draw())
        self.bind('<Button-1>', self._drag)
        self.bind('<B1-Motion>', self._drag)
        self.bind('<Left>', lambda e: self.command(max(self.low, self.value-1)))
        self.bind('<Right>', lambda e: self.command(min(self.high, self.value+1)))
        self.bind('<FocusIn>', lambda e: self._draw())
        self.bind('<FocusOut>', lambda e: self._draw())

    def _drag(self, event):
        self.focus_set()
        ratio = (event.x-10) / max(1, self.winfo_width()-20)
        self.command(round(self.low + min(1, max(0, ratio))*(self.high-self.low)))

    def set(self, value, high=None):
        if high is not None:
            self.high = high
        self.value = value
        self._draw()

    def _draw(self):
        self.delete('all')
        width = self.winfo_width()-20
        if width <= 0:
            return
        x = 10 + width*(self.value-self.low)/max(1, self.high-self.low)
        self.create_line(10, 12, 10+width, 12, fill=self.theme.edge, width=6, capstyle='round')
        self.create_line(10, 12, x, 12, fill=self.theme.accent, width=6, capstyle='round')
        self.create_oval(x-7, 5, x+7, 19, fill=self.theme.card, outline=self.theme.accent,
                         width=4 if self.focus_get() == self else 3)
