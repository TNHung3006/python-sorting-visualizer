# Chương trình Mô phỏng 5 Thuật toán Sắp xếp bằng Python

**Đề tài Đồ án Cơ sở ngành:** Xây dựng chương trình mô phỏng và minh họa trực quan 5 thuật toán sắp xếp (`Bubble Sort`, `Selection Sort`, `Insertion Sort`, `Merge Sort`, `Quick Sort`) bằng ngôn ngữ Python.

- **Sinh viên thực hiện:** Trần Ngọc Hùng — MSSV: `66131218` — Lớp: `66.CNPM`
- **Giảng viên hướng dẫn:** Bùi Thị Hồng Minh — Khoa Công nghệ Thông tin, Trường Đại học Nha Trang

---

## 1. Tính năng hoàn thiện

- **5 thuật toán sắp xếp (Generator `yield` / `yield from`):**
  - Nhóm cơ bản $O(n^2)$: `Bubble Sort` (có cờ dừng sớm), `Selection Sort`, `Insertion Sort`.
  - Nhóm chia để trị $O(n \log n)$: `Merge Sort`, `Quick Sort`.
- **Quản lý dữ liệu đầu vào linh hoạt ($5 \le n \le 100$):**
  - Sinh mảng theo 3 chế độ phân phối (*Ngẫu nhiên*, *Gần sắp xếp*, *Đảo ngược*).
  - Hỗ trợ **số nguyên, số thực (`float`) và số âm** (tự động vẽ trục `0` trên Canvas).
  - Nhập mảng thủ công và **nạp trực tiếp từ tệp ngoài (`.txt` / `.csv`)** kèm kiểm tra hợp lệ.
- **Điều khiển mô phỏng & Code Panel đồng bộ:**
  - Chỉnh tốc độ thời gian thực (`1–1000 ms`), **Tạm dừng / Tiếp tục**, **Bước tới (Step Forward)**, **Quay lùi từng bước (Step Back)** qua lịch sử `history`, và **Đặt lại (`deepcopy`)**.
  - Khung **Code Panel** tự động tô sáng dòng lệnh đang thực thi đồng bộ với màu cột trên biểu đồ.
- **Chế độ So sánh tốc độ 2 thuật toán:**
  - Chạy đua trực quan song song 2 thuật toán bất kỳ trên cùng bản sao mảng gốc (`copy.deepcopy`), đo thời gian thực thi CPU thực tế bằng `time.perf_counter()`, số phép so sánh và số phép hoán đổi/gán.

---

## 2. Cấu trúc thư mục dự án

```text
sort/
├── main.py                         # Điểm khởi chạy ứng dụng chính
├── config.py                       # Cấu hình cửa sổ, bảng màu 5 thuật toán và mã minh họa (PSEUDOCODE)
├── data_manager.py                 # Sinh mảng (3 chế độ), hỗ trợ số thực/âm, đọc tệp .txt/.csv, deepcopy
├── sorting_algorithms.py           # 5 thuật toán sắp xếp (Generator yield / yield from) & benchmark perf_counter
├── visualizer_gui.py               # Giao diện SortLab, điều khiển mô phỏng và so sánh
├── sortlab_widgets.py              # Thanh trượt, nút điều khiển và giao diện sáng/tối
├── sortlab_chart.py                # Biểu đồ cột và chú giải trạng thái
├── sample_data/                    # Dữ liệu mẫu kiểm thử (.txt / .csv)
│   ├── sample_array.txt
│   ├── sample_float.txt
│   └── sample_float_negative.csv
└── tests/                          # Bộ kiểm thử tổng thể (Unit Tests)
    └── test_sorting.py
```

---

## 3. Hướng dẫn chạy chương trình

Yêu cầu: **Python 3.10+** (chỉ sử dụng thư viện chuẩn `tkinter`, không cần cài thư viện ngoài).

Chạy ứng dụng giao diện chính:
```bash
python main.py
```

### Sử dụng SortLab

Hai tab **Mô phỏng** và **So sánh** dùng chung mảng gốc. Chọn một trong ba cách nhập trên thanh công cụ:

- **Số phần tử**: nhập 5–100, chọn phân phối và tùy chọn **Số thực/âm**, rồi nhấn **Tạo mảng** hoặc Enter.
- **Nhập mảng**: nhập hoặc dán dãy số, ví dụ `12.5, -8, 0, 34, 7`, rồi nhấn **Áp dụng** hoặc Ctrl+Enter.
- **Mở tệp**: chọn tệp `.txt` hoặc `.csv` chứa các số, không có tiêu đề. Có thể thử các tệp trong `sample_data/`.

Trong **Mô phỏng**, nhấn **Bắt đầu** hoặc tiến từng bước. Kéo **Lịch sử bước** để xem lại các bước đã chạy. Dòng mã được tô sáng và phần giải thích thay đổi theo bước đang xem. Trong **So sánh**, chọn thuật toán ở đầu mỗi biểu đồ. Biểu tượng mặt trăng/mặt trời chuyển giữa giao diện sáng và tối.

Chạy bộ kiểm thử tự động (Unit Test):
```bash
python -m unittest discover -s tests -v
```
