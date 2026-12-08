"""Chương trình CLI quản lý và xem sao kê tài khoản MB Bank."""

from sao_ke import (
    add_tx,
    benchmark,
    capacity_steps,
    latest_first,
    make_txs,
)

MENU_TEXT = """===== MB BANK - SAO KÊ TÀI KHOẢN =====
1. Xem sao kê gần nhất
2. Ghi giao dịch
3. Quan sát dung lượng list
4. Đo bản cũ và bản mới
5. Thoát"""


def _format_signed_vnd(amount):
    """Định dạng số tiền kèm dấu +/- và dấu chấm phân cách hàng nghìn."""
    sign = "+" if amount > 0 else "-"
    formatted_num = f"{abs(amount):,}".replace(",", ".")
    return f"{sign}{formatted_num}đ"


def _read_positive_int(prompt, error_msg, max_val=None):
    """Đọc số nguyên dương từ bàn phím; kiểm tra cận trên nếu có."""
    raw = input(prompt).strip()
    if not raw.isdigit():
        raise ValueError(error_msg)
    val = int(raw)
    if val < 1 or (max_val is not None and val > max_val):
        raise ValueError(error_msg)
    return val


def run_cli():
    txs = make_txs()

    while True:
        print(MENU_TEXT)
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            try:
                k = _read_positive_int(
                    "Số giao dịch: ",
                    "Số giao dịch phải là số nguyên dương",
                )
                recent = latest_first(txs, k)
                for code, desc, amount in recent:
                    print(f"{code} | {desc} | {_format_signed_vnd(amount)}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "2":
            desc = input("Nội dung: ")
            raw_amount = input("Số tiền (âm là tiền ra): ")
            try:
                tx = add_tx(txs, desc, raw_amount)
                print(f"Đã ghi {tx[0]}: {_format_signed_vnd(tx[2])}.")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "3":
            try:
                n = _read_positive_int(
                    "Số phần tử (1-100): ",
                    "Số phần tử phải là số nguyên từ 1 đến 100",
                    max_val=100,
                )
                steps = capacity_steps(n)
                print("số phần tử | getsizeof (byte)")
                for count, size_bytes in steps:
                    print(f"{count} | {size_bytes}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "4":
            rows = benchmark((20000, 40000, 80000), number=1)
            print("n | insert(0) (ms) | đọc từ cuối (ms)")
            for n, slow_ms, fast_ms in rows:
                print(f"{n} | {slow_ms} | {fast_ms}")
        elif choice == "5":
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    run_cli()