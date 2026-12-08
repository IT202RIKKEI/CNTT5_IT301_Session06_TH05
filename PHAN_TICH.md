# Phân tích và thiết kế: MB Bank Statement CLI

## 1. Input / Output & Luồng chương trình

* **Chức năng 1 — Xem sao kê gần nhất (`latest_first(txs, k)`):**
  * Đầu vào: số nguyên dương `k`.
  * Hợp lệ: duyệt ngược `txs` từ `len(txs) - 1` lùi tối đa `k` bước, thêm vào list kết quả và in `<mã> | <nội dung> | <+/-tiền>`.
  * Bẫy: `k > len(txs)` $\rightarrow$ in toàn bộ lịch sử từ mới đến cũ; `txs` rỗng $\rightarrow$ không in dòng giao dịch nào; `k` không phải số nguyên dương $\rightarrow$ `Lỗi: Số giao dịch phải là số nguyên dương`.
* **Chức năng 2 — Ghi giao dịch (`add_tx(txs, raw_desc, raw_amount)`):**
  * Đầu vào: chuỗi nội dung và chuỗi số tiền nguyên khác `0` (cho phép dấu `+` hoặc `-`).
  * Hợp lệ: tự sinh mã `MB006`, `MB007`..., nối `[mã, nội dung, số tiền]` vào cuối `txs`, in `Đã ghi <mã>: <+/-tiền>.`.
  * Bẫy: nội dung rỗng/toàn dấu cách $\rightarrow$ `Lỗi: Nội dung không được để trống`; số tiền bằng `0`, `-0`, số thực `1.5`, chữ hoặc chỉ có dấu $\rightarrow$ `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)`.
* **Chức năng 3 — Quan sát dung lượng list (`capacity_steps(n)`):**
  * Đầu vào: số nguyên `n` (`1..100`).
  * Hợp lệ: thêm lần lượt `n` phần tử vào list rỗng bằng `append`, ghi lại các cặp `(số phần tử, sys.getsizeof(data))` mỗi khi kích thước bộ nhớ thay đổi.
  * Bẫy: `n` ngoài `1..100` hoặc không phải số nguyên $\rightarrow$ `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100`.
* **Chức năng 4 — Đo bản cũ và bản mới (`benchmark`):** chạy đo thời gian (ms) với `n = 20.000, 40.000, 80.000` cho `statement_slow` và `latest_first`.
* **Chức năng 5 — Thoát:** in `Cảm ơn quý khách đã sử dụng MB Bank!` và dừng chương trình. Nhập menu sai $\rightarrow$ `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 2. Phân tích thuật toán sao kê & Số liệu đo (`n` gấp đôi)

* **Số phần tử bị dịch trong `statement_slow`:** Khi chèn phần tử thứ $i$ ($i = 0, 1, \dots, n - 1$) vào đầu list bằng `insert(0, tx)`, phải dịch toàn bộ $i$ phần tử hiện có sang phải:
  $$\sum_{i=0}^{n-1} i = \frac{n(n - 1)}{2} \text{ phần tử}$$
* **Big-O hai cách:**
  * `statement_slow` (`insert(0, ...)`): Thời gian **$O(n^2)$**, bộ nhớ phụ $O(n)$.
  * `latest_first` (đọc chỉ số từ cuối + `append`): Thời gian **$O(k) \subseteq O(n)$**, bộ nhớ phụ $O(k) \subseteq O(n)$.
* **Bảng số đo chức năng 4 (Python 64-bit tham chiếu):**

| `n` | `insert(0)` (ms) | Đọc từ cuối (ms) | Nhận xét khi `n` gấp đôi |
|---|---|---|---|
| `20000` | ~66.9 | ~1.25 | Mốc cơ sở |
| `40000` | ~266.9 | ~2.67 | `insert(0)` tăng **~4 lần** ($2^2$); đọc từ cuối tăng **~2 lần** |
| `80000` | ~1080.5 | ~5.08 | `insert(0)` tiếp tục tăng **~4 lần**; đọc từ cuối tăng **~2 lần** |

## 3. Các mốc đổi dung lượng list (`n = 40`, Python 64-bit)

Mỗi con trỏ tham chiếu trên Python 64-bit chiếm **8 byte**; phần đầu (header) của một `list` rỗng chiếm **56 byte**.

| Mốc số phần tử | `getsizeof` (byte) | Tăng thêm (byte) | Số ô chứa mới cấp thêm |
|---|---|---|---|
| `0` | `56` | — | `0` ô |
| `1` | `88` | `+32` | `4` ô |
| `5` | `120` | `+32` | `4` ô (tổng `8` ô) |
| `9` | `184` | `+64` | `8` ô (tổng `16` ô) |
| `17` | `248` | `+64` | `8` ô (tổng `24` ô) |
| `25` | `312` | `+64` | `8` ô (tổng `32` ô) |
| `33` | `376` | `+64` | `8` ô (tổng `40` ô) |

* **Vì sao `append` trung bình vẫn nhanh ($O(1)$ khấu hao):** CPython cấp phát dư vùng nhớ theo tỉ lệ tăng trưởng hình học (khoảng $1.125\times$ cộng thêm một hằng số nhỏ, làm tròn bội số 4 ô). Nhờ vậy, chi phí sao chép toàn bộ tham chiếu sang vùng nhớ mới chỉ thỉnh thoảng mới xảy ra và được trải đều cho hàng loạt lượt `append` kế tiếp mà không cần cấp phát lại, giữ độ phức tạp trung bình mỗi lần `append` là **$O(1)$ khấu hao**.