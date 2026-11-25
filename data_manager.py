"""
Mô-đun quản lý dữ liệu đầu vào và thống kê (data_manager.py).
Khởi tạo mảng ngẫu nhiên (5 <= n <= 100), nhập mảng thủ công kèm kiểm tra hợp lệ,
và lưu giữ bản sao mảng gốc (deep copy) để phục vụ chức năng Đặt lại (Reset).
"""

import random
import copy
import re
from config import MIN_SIZE, MAX_SIZE, MIN_VAL, MAX_VAL


class DataManager:
    def __init__(self):
        self.original_array = []
        self.current_array = []

    def generate_random_array(self, n: int) -> list[int]:
        """
        Tự động sinh mảng gồm n phần tử ngẫu nhiên (MIN_SIZE <= n <= MAX_SIZE).
        """
        if not (MIN_SIZE <= n <= MAX_SIZE):
            raise ValueError(
                f"Số lượng phần tử n phải nằm trong khoảng từ {MIN_SIZE} đến {MAX_SIZE}!"
            )

        self.original_array = [random.randint(MIN_VAL, MAX_VAL) for _ in range(n)]
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array

    def parse_manual_input(self, raw_text: str) -> list[int]:
        """
        Đọc dãy số người dùng nhập (cách nhau bằng dấu phẩy hoặc khoảng trắng),
        kiểm tra hợp lệ (validation) và lưu vào mảng.
        """
        cleaned = raw_text.strip()
        if not cleaned:
            raise ValueError("Vui lòng nhập dãy số vào ô nhập mảng thủ công!")

        # Tách chuỗi theo dấu phẩy hoặc khoảng trắng
        tokens = [tok for tok in re.split(r"[\s,]+", cleaned) if tok]

        if not (MIN_SIZE <= len(tokens) <= MAX_SIZE):
            raise ValueError(
                f"Số lượng phần tử nhập vào phải từ {MIN_SIZE} đến {MAX_SIZE} phần tử (hiện tại: {len(tokens)})."
            )

        parsed_array = []
        for tok in tokens:
            try:
                val = int(tok)
            except ValueError:
                raise ValueError(f"Giá trị '{tok}' không phải là số nguyên hợp lệ!")

            if val <= 0:
                raise ValueError(
                    f"Vui lòng nhập các số nguyên dương (> 0) để hiển thị chiều cao cột trực quan (giá trị lỗi: {val})."
                )
            parsed_array.append(val)

        self.original_array = parsed_array
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array

    def reset_array(self) -> list[int]:
        """
        Khôi phục mảng hiện tại về trạng thái mảng gốc ban đầu.
        """
        self.current_array = copy.deepcopy(self.original_array)
        return self.current_array
