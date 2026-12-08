"""Xử lý sao kê tài khoản, ghi giao dịch và đo hiệu năng list tại MB Bank."""

import sys
import time


def make_txs():
    """Trả về 5 giao dịch mẫu (cũ trước, mới sau)."""
    return [
        ["MB001", "Lương tháng 10", 15000000],
        ["MB002", "Thanh toán tiền điện", -650000],
        ["MB003", "Chuyển khoản cho mẹ", -2000000],
        ["MB004", "Hoàn tiền Shopee", 120000],
        ["MB005", "Tiền nhà", -4500000],
    ]


def make_big_txs(n):
    """Tạo lịch sử giả lập gồm n giao dịch đánh mã từ MB000001 đến MB{n}."""
    width = max(3, len(str(n)))
    return [
        [f"MB{i:0{width}d}", f"Giao dịch {i}", -10000 if i % 2 else 20000]
        for i in range(1, n + 1)
    ]


def statement_slow(txs):
    """Dựng sao kê mới nhất trước bằng cách chèn đầu list (O(n^2))."""
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def latest_first(txs, k=None):
    """Trả về k giao dịch mới nhất trước bằng cách đọc chỉ số từ cuối và append."""
    total = len(txs)
    if total == 0:
        return []

    if k is None or k > total:
        count = total
    elif k <= 0:
        return []
    else:
        count = k

    result = []
    stop_idx = total - count - 1
    for idx in range(total - 1, stop_idx, -1):
        result.append(txs[idx])
    return result


def add_tx(txs, raw_desc, raw_amount):
    """Thêm giao dịch mới vào cuối lịch sử; trả về giao dịch vừa tạo."""
    if not isinstance(raw_desc, str) or not raw_desc.strip():
        raise ValueError("Nội dung không được để trống")
    desc = raw_desc.strip()

    if isinstance(raw_amount, bool):
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    if isinstance(raw_amount, int):
        amount = raw_amount
    elif isinstance(raw_amount, str):
        text = raw_amount.strip()
        if not text:
            raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
        digits = text[1:] if text[0] in ("+", "-") else text
        if not digits.isdigit():
            raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
        amount = int(text)
    else:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    if amount == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    next_num = len(txs) + 1
    width = max(3, len(str(next_num)))
    code = f"MB{next_num:0{width}d}"
    tx = [code, desc, amount]
    txs.append(tx)
    return tx


def capacity_steps(n):
    """Thêm lần lượt n phần tử vào list rỗng và ghi lại các mốc đổi getsizeof."""
    if type(n) is not int or n < 1 or n > 100:
        raise ValueError("Số phần tử phải là số nguyên từ 1 đến 100")

    data = []
    steps = [(0, sys.getsizeof(data))]
    for _ in range(n):
        data.append(0)
        current_size = sys.getsizeof(data)
        if current_size != steps[-1][1]:
            steps.append((len(data), current_size))
    return steps


def benchmark(sizes=(20000, 40000, 80000), number=1):
    """Đo thời gian (ms) giữa statement_slow và latest_first qua các kích thước n."""
    results = []
    for n in sizes:
        txs = make_big_txs(n)

        start_slow = time.perf_counter()
        for _ in range(number):
            statement_slow(txs)
        slow_ms = (time.perf_counter() - start_slow) * 1000 / number

        start_fast = time.perf_counter()
        for _ in range(number):
            latest_first(txs, n)
        fast_ms = (time.perf_counter() - start_fast) * 1000 / number

        results.append((n, round(slow_ms, 2), round(fast_ms, 2)))
    return results