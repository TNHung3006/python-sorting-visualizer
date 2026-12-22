"""
Mô-đun cấu hình hằng số toàn cục cho chương trình mô phỏng 5 thuật toán sắp xếp.
Đề tài: Xây dựng chương trình mô phỏng 5 thuật toán sắp xếp bằng Python.
"""

# 1. Cấu hình cửa sổ giao diện chính (Tkinter GUI)
WINDOW_TITLE = "Chương trình Mô phỏng 5 Thuật toán Sắp xếp"
WINDOW_WIDTH = 1260
WINDOW_HEIGHT = 690

# Cấu hình kích thước vùng vẽ đồ họa (Canvas)
CANVAS_WIDTH = 760
CANVAS_HEIGHT = 415

# Cấu hình kích thước mỗi Canvas trong chế độ So sánh 2 thuật toán
COMPARE_CANVAS_WIDTH = 575
COMPARE_CANVAS_HEIGHT = 315

# 2. Cấu hình giới hạn dữ liệu mảng đầu vào
MIN_SIZE = 5
MAX_SIZE = 100
DEFAULT_SIZE = 20

MIN_VAL = 5
MAX_VAL = 100
MIN_NEG_VAL = -50
MAX_NEG_VAL = 80

# Các chế độ phân phối mảng & chiều sắp xếp
DISTRIBUTION_MODES = ["Ngẫu nhiên", "Gần sắp xếp", "Đảo ngược"]
SORT_ORDERS = ["Tăng dần", "Giảm dần"]

# Cấu hình tốc độ mô phỏng (delay tính bằng mili-giây)
MIN_DELAY_MS = 1
MAX_DELAY_MS = 1000
DEFAULT_DELAY_MS = 80

# 3. Quy ước màu sắc trạng thái các cột cho cả 5 thuật toán
COLOR_DEFAULT = "#5DADE2"     # Xanh dương nhạt: Chưa xét
COLOR_COMPARING = "#F4D03F"   # Vàng: Đang so sánh (comparing)
COLOR_SWAPPING = "#E74C3C"    # Đỏ: Đang hoán đổi / Dịch chuyển / Ghi đè (swapping)
COLOR_MIN = "#E67E22"         # Cam: Min/Max tạm thời (Selection) / Nửa phải (Merge)
COLOR_KEY = "#9B59B6"         # Tím: Phần tử khóa Key (Insertion)
COLOR_LEFT_HALF = "#2980B9"   # Xanh dương đậm: Vùng mảng con Trái (Merge Sort)
COLOR_RIGHT_HALF = "#E67E22"  # Cam: Vùng mảng con Phải (Merge Sort)
COLOR_PIVOT = "#8E44AD"       # Tím đậm: Phần tử chốt Pivot (Quick Sort)
COLOR_SORTED = "#2ECC71"      # Xanh lá cây: Đã đúng vị trí (sorted)

# Màu nền, giao diện và màu tô cú pháp (Syntax Highlighting - VS Code Dark+)
COLOR_CANVAS_BG = "#FFFFFF"
COLOR_BAR_OUTLINE = "#2C3E50"
COLOR_TEXT = "#1B2631"
COLOR_ZERO_LINE = "#7F8C8D"

# Tông nền giao diện sáng hiện đại (Flat Light)
COLOR_APP_BG = "#F1F5F9"
COLOR_PANEL_BG = "#F8FAFC"
COLOR_STATS_BG = "#EEF2F7"
COLOR_SUMMARY_BG = "#EFF6FF"
COLOR_BORDER = "#CBD5E1"
COLOR_MUTED_TEXT = "#475569"

COLOR_CODE_BG = "#1E1E1E"
COLOR_CODE_FG = "#D4D4D4"
COLOR_CODE_HIGHLIGHT = "#264F78"
COLOR_CODE_LINENUM = "#858585"
COLOR_CODE_KEYWORD = "#C586C0"
COLOR_CODE_DEF = "#569CD6"
COLOR_CODE_FUNC = "#DCDCAA"
COLOR_CODE_NUMBER = "#B5CEA8"
COLOR_CODE_COMMENT = "#6A9955"

# 4. Mã minh họa (Pseudocode) đa ngôn ngữ (Python / C++ / Java) đồng bộ 1-1 từng dòng
CODE_LANGUAGES = ["Python", "C++", "Java"]

PSEUDOCODE = {
    "Bubble Sort": [
        "def bubble_sort(arr):",
        "    for i in range(n - 1):",
        "        swapped = False",
        "        for j in range(n - 1 - i):",
        "            if need_swap(arr[j], arr[j+1]):",
        "                swap(arr[j], arr[j + 1])",
        "                swapped = True  # Đã đổi",
        "        if not swapped: break   # Dừng sớm",
        "    return arr                  # Hoàn tất",
    ],
    "Selection Sort": [
        "def selection_sort(arr):",
        "    for i in range(n - 1):",
        "        best = i                # Chọn mốc",
        "        for j in range(i + 1, n):",
        "            if is_better(arr[j], arr[best]):",
        "                best = j        # Cập nhật",
        "        if best != i:",
        "            swap(arr[i], arr[best])",
        "    return arr                  # Hoàn tất",
    ],
    "Insertion Sort": [
        "def insertion_sort(arr):",
        "    for i in range(1, n):",
        "        key = arr[i]; j = i - 1 # Chọn key",
        "        while j >= 0:",
        "            if should_shift(arr[j], key):",
        "                arr[j + 1] = arr[j]",
        "                j -= 1          # Dịch phải",
        "            else: break",
        "        arr[j + 1] = key        # Chèn key",
        "    return arr                  # Hoàn tất",
    ],
    "Merge Sort": [
        "def merge_sort(arr, left, right):",
        "    if left >= right: return",
        "    mid = (left + right) // 2   # Chia đôi",
        "    merge_sort(arr, left, mid)  # Nửa Trái",
        "    merge_sort(arr, mid+1, right)# Nửa Phải",
        "    # Trộn nửa Trái (Xanh) & Phải (Cam)",
        "    while i < len(L) and j < len(R):",
        "        if pick_left(L[i], R[j]): arr[k]=L[i]",
        "        else:                     arr[k]=R[j]",
        "    # Ghi phần tử còn lại của L hoặc R",
        "    return arr                  # Hoàn tất",
    ],
    "Quick Sort": [
        "def quick_sort(arr, low, high):",
        "    if low < high:",
        "        pivot = arr[high]       # Chọn Pivot",
        "        i = low - 1",
        "        for j in range(low, high):",
        "            if before_pivot(arr[j], pivot):",
        "                i += 1; swap(arr[i], arr[j])",
        "        swap(arr[i+1], arr[high]) # Chốt Pivot",
        "        quick_sort(arr, low, p - 1)",
        "        quick_sort(arr, p + 1, high)",
        "    return arr                  # Hoàn tất",
    ],
}

PSEUDOCODE_BY_LANG = {
    "Python": PSEUDOCODE,
    "C++": {
        "Bubble Sort": [
            "void bubbleSort(double a[], int n) {",
            "  for (int i = 0; i < n - 1; i++) {",
            "    bool swapped = false;",
            "    for (int j = 0; j < n - 1 - i; j++) {",
            "      if (needSwap(a[j], a[j + 1])) {",
            "        swap(a[j], a[j + 1]);",
            "        swapped = true;   // Đã đổi",
            "    } if (!swapped) break; // Dừng sớm",
            "  }                       // Hoàn tất",
        ],
        "Selection Sort": [
            "void selectionSort(double a[], int n) {",
            "  for (int i = 0; i < n - 1; i++) {",
            "    int best = i;         // Chọn mốc",
            "    for (int j = i + 1; j < n; j++)",
            "      if (isBetter(a[j], a[best]))",
            "        best = j;         // Cập nhật",
            "    if (best != i)",
            "      swap(a[i], a[best]);",
            "  }                       // Hoàn tất",
        ],
        "Insertion Sort": [
            "void insertionSort(double a[], int n) {",
            "  for (int i = 1; i < n; i++) {",
            "    double key = a[i]; int j = i - 1;",
            "    while (j >= 0) {",
            "      if (shouldShift(a[j], key)) {",
            "        a[j + 1] = a[j];  // Dịch phải",
            "        j--;",
            "      } else break;",
            "    } a[j + 1] = key;     // Chèn key",
            "  }                       // Hoàn tất",
        ],
        "Merge Sort": [
            "void mergeSort(double a[], int l, int r) {",
            "  if (l >= r) return;",
            "  int m = (l + r) / 2;    // Chia đôi",
            "  mergeSort(a, l, m);     // Nửa Trái",
            "  mergeSort(a, m + 1, r); // Nửa Phải",
            "  // Trộn nửa Trái (Xanh) & Phải (Cam)",
            "  while (i < n1 && j < n2) {",
            "    if (pickLeft(L[i], R[j])) a[k]=L[i++];",
            "    else                      a[k]=R[j++];",
            "  } // Ghi phần tử còn lại của L / R",
            "}                         // Hoàn tất",
        ],
        "Quick Sort": [
            "void quickSort(double a[], int lo, int hi) {",
            "  if (lo < hi) {",
            "    double pivot = a[hi]; // Chọn Pivot",
            "    int i = lo - 1;",
            "    for (int j = lo; j < hi; j++)",
            "      if (beforePivot(a[j], pivot))",
            "        swap(a[++i], a[j]);",
            "    swap(a[i + 1], a[hi]);// Chốt Pivot",
            "    quickSort(a, lo, p - 1);",
            "    quickSort(a, p + 1, hi);",
            "  }                       // Hoàn tất",
        ],
    },
    "Java": {
        "Bubble Sort": [
            "void bubbleSort(double[] a, int n) {",
            "  for (int i = 0; i < n - 1; i++) {",
            "    boolean swapped = false;",
            "    for (int j = 0; j < n - 1 - i; j++) {",
            "      if (needSwap(a[j], a[j + 1])) {",
            "        swap(a, j, j + 1);",
            "        swapped = true;   // Đã đổi",
            "    } if (!swapped) break; // Dừng sớm",
            "  }                       // Hoàn tất",
        ],
        "Selection Sort": [
            "void selectionSort(double[] a, int n) {",
            "  for (int i = 0; i < n - 1; i++) {",
            "    int best = i;         // Chọn mốc",
            "    for (int j = i + 1; j < n; j++)",
            "      if (isBetter(a[j], a[best]))",
            "        best = j;         // Cập nhật",
            "    if (best != i)",
            "      swap(a, i, best);",
            "  }                       // Hoàn tất",
        ],
        "Insertion Sort": [
            "void insertionSort(double[] a, int n) {",
            "  for (int i = 1; i < n; i++) {",
            "    double key = a[i]; int j = i - 1;",
            "    while (j >= 0) {",
            "      if (shouldShift(a[j], key)) {",
            "        a[j + 1] = a[j];  // Dịch phải",
            "        j--;",
            "      } else break;",
            "    } a[j + 1] = key;     // Chèn key",
            "  }                       // Hoàn tất",
        ],
        "Merge Sort": [
            "void mergeSort(double[] a, int l, int r) {",
            "  if (l >= r) return;",
            "  int m = (l + r) / 2;    // Chia đôi",
            "  mergeSort(a, l, m);     // Nửa Trái",
            "  mergeSort(a, m + 1, r); // Nửa Phải",
            "  // Trộn nửa Trái (Xanh) & Phải (Cam)",
            "  while (i < n1 && j < n2) {",
            "    if (pickLeft(L[i], R[j])) a[k]=L[i++];",
            "    else                      a[k]=R[j++];",
            "  } // Ghi phần tử còn lại của L / R",
            "}                         // Hoàn tất",
        ],
        "Quick Sort": [
            "void quickSort(double[] a, int lo, int hi) {",
            "  if (lo < hi) {",
            "    double pivot = a[hi]; // Chọn Pivot",
            "    int i = lo - 1;",
            "    for (int j = lo; j < hi; j++)",
            "      if (beforePivot(a[j], pivot))",
            "        swap(a, ++i, j);",
            "    swap(a, i + 1, hi);   // Chốt Pivot",
            "    quickSort(a, lo, p - 1);",
            "    quickSort(a, p + 1, hi);",
            "  }                       // Hoàn tất",
        ],
    },
}
