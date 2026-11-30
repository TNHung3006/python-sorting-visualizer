"""
Điểm khởi chạy chính của chương trình (main.py).
"""

import tkinter as tk
from visualizer_gui import SortingVisualizerGUI


def main():
    root = tk.Tk()
    app = SortingVisualizerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
