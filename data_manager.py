"""
Mô-đun quản lý dữ liệu đầu vào (data_manager.py).
- Khởi tạo mảng theo nhiều chế độ phân phối (Ngẫu nhiên, Gần sắp xếp, Đảo ngược) từ 5 đến 100 phần tử.
- Hỗ trợ dữ liệu số nguyên, số thực (float) và số âm.
- Đọc mảng từ chuỗi nhập thủ công hoặc từ tệp ngoài (.txt / .csv) kèm kiểm tra hợp lệ.
- Lưu giữ bản sao mảng gốc (deep copy) để phục vụ Đặt lại (Reset) và So sánh công bằng 2 thuật toán.
"""

import copy
import math
import random
import re

from config import (
    MIN_SIZE,
    MAX_SIZE,
    MIN_VAL,
    MAX_VAL,
    MIN_NEG_VAL,
    MAX_NEG_VAL,
)


def format_number(val: float) -> str:
    """Định dạng gọn giá trị số để hiển thị trên nhãn cột và ô nhập liệu."""
    if float(val).is_integer():
        return str(int(val))
    return f"{val:.2f}".rstrip("0").rstrip(".")


class DataManager:
    def __init__(self):
        self.original_array: list[float] = []
        self.current_array: list[float] = []

    def generate_array(
        self,
        n: int,
        mode: str = "Ngẫu nhiên",
        allow_float: bool = False,
        allow_negative: bool = False,
    ) -> list[float]:
        """
        Sinh mảng gồm n phần tử (MIN_SIZE <= n <= MAX_SIZE) theo chế độ phân phối:
        - 'Ngẫu nhiên'
        - 'Gần sắp xếp'
        - 'Đảo ngược'
        """
        if not (MIN_SIZE <= n <= MAX_SIZE):
            raise ValueError(
                f"Số lượng phần tử n phải nằm trong khoảng từ {MIN_SIZE} đến {MAX_SIZE}!"
            )

        low = MIN_NEG_VAL if allow_negative else MIN_VAL
        high = MAX_NEG_VAL if allow_negative else MAX_VAL

        if allow_float:
            arr = [round(random.uniform(low, high), 1) for _ in range(n)]
        else:
            arr = [float(random.randint(low, high)) for _ in range(n)]

        if mode == "Đảo ngược":
            arr.sort(reverse=True)
        elif mode == "Gần sắp xếp":
            arr.sort()
            # Hoán đổi ngẫu nhiên một vài cặp kề nhau (~15% số phần tử)
            num_swaps = max(1, n // 6)
            for _ in range(num_swaps):
                idx = random.randint(0, n - 2)
                arr[idx], arr[idx + 1] = arr[idx + 1], arr[idx]

        self.original_array = arr
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array

    def generate_random_array(self, n: int) -> list[float]:
        """Hàm tương thích nhanh: sinh mảng số nguyên ngẫu nhiên (MIN_SIZE <= n <= MAX_SIZE)."""
        return self.generate_array(n, mode="Ngẫu nhiên", allow_float=False, allow_negative=False)

    def _parse_tokens(self, tokens: list[str]) -> list[float]:
        """Kiểm tra tính hợp lệ của danh sách chuỗi số (hỗ trợ số nguyên, số thực và số âm)."""
        if not (MIN_SIZE <= len(tokens) <= MAX_SIZE):
            raise ValueError(
                f"Số lượng phần tử phải từ {MIN_SIZE} đến {MAX_SIZE} phần tử (hiện tại: {len(tokens)})."
            )

        parsed_array: list[float] = []
        for tok in tokens:
            try:
                val = float(tok)
            except ValueError:
                raise ValueError(f"Giá trị '{tok}' không phải là số hợp lệ!")

            if math.isnan(val) or math.isinf(val):
                raise ValueError(f"Giá trị '{tok}' không hợp lệ (NaN/Inf)!")

            parsed_array.append(val)

        return parsed_array

    def parse_manual_input(self, raw_text: str) -> list[float]:
        """
        Đọc dãy số người dùng nhập (cách nhau bằng dấu phẩy, chấm phẩy hoặc khoảng trắng),
        hỗ trợ cả số thực (float) và số âm.
        """
        cleaned = raw_text.strip()
        if not cleaned:
            raise ValueError("Vui lòng nhập dãy số vào ô nhập mảng thủ công!")

        tokens = [tok for tok in re.split(r"[\s,;]+", cleaned) if tok]
        parsed_array = self._parse_tokens(tokens)

        self.original_array = parsed_array
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array

    def load_from_file(self, file_path: str) -> list[float]:
        """
        Đọc mảng số từ tệp ngoài (.txt hoặc .csv), hỗ trợ số thực và số âm.
        Các số có thể ngăn cách bởi dấu phẩy, chấm phẩy, khoảng trắng hoặc xuống dòng.
        """
        try:
            with open(file_path, "r", encoding="utf-8-sig") as f:
                content = f.read()
        except OSError as err:
            raise ValueError(f"Không thể mở tệp '{file_path}': {err}")

        cleaned = content.strip()
        if not cleaned:
            raise ValueError("Tệp dữ liệu đang rỗng!")

        tokens = [tok for tok in re.split(r"[\s,;]+", cleaned) if tok]
        parsed_array = self._parse_tokens(tokens)

        self.original_array = parsed_array
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array

    def reset_array(self) -> list[float]:
        """Khôi phục mảng hiện tại về trạng thái mảng gốc ban đầu."""
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array

    def get_original_copy(self) -> list[float]:
        """Trả về một bản sao độc lập (deep copy) của mảng gốc để so sánh công bằng."""
        return copy.deepcopy(self.original_array)
