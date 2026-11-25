# Chương trình Mô phỏng 5 Thuật toán Sắp xếp bằng Python

**Đề tài Đồ án Cơ sở ngành:** Xây dựng chương trình mô phỏng và minh họa trực quan 5 thuật toán sắp xếp (`Bubble Sort`, `Selection Sort`, `Insertion Sort`, `Merge Sort`, `Quick Sort`) bằng ngôn ngữ Python.

- **Sinh viên thực hiện:** Trần Ngọc Hùng — MSSV: `66131218` — Lớp: `66.CNPM`
- **Giảng viên hướng dẫn:** Bùi Thị Hồng Minh — Khoa Công nghệ Thông tin, Trường Đại học Nha Trang

---

## 1. Cấu trúc thư mục dự án

```text
sort/
├── main.py                  # Điểm khởi chạy ứng dụng chính
├── config.py                # Cấu hình kích thước cửa sổ (1000x650), giới hạn n (5..100), bảng màu
├── data_manager.py          # Quản lý khởi tạo mảng ngẫu nhiên, nhập mảng thủ công và lưu bản sao mảng gốc
├── sorting_algorithms.py    # Cài đặt các thuật toán sắp xếp dưới dạng Generator (yield)
├── visualizer_gui.py        # Giao diện đồ họa Tkinter, hàm vẽ cột động draw_bars() và vòng lặp after()
├── sample_data/             # Dữ liệu mẫu phục vụ tính năng đọc/xuất tệp ở các tuần tiếp theo
│   └── sample_array.txt
└── tests/                   # Bộ kiểm thử tự động (Unit Tests)
    └── test_sorting.py
```

## 2. Hướng dẫn chạy chương trình

Yêu cầu: **Python 3.10+** (sử dụng thư viện chuẩn `tkinter`, không cần cài thêm thư viện ngoài).

Chạy ứng dụng giao diện chính:
```bash
python main.py
```

Chạy bộ kiểm thử tự động (Unit Test):
```bash
python -m unittest discover -s tests
```
