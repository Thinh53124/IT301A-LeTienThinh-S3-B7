"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]

def make_books():
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]

def make_big_books(n):
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank

def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"

def add_tx(book, code_text, amount_text):
    code = str(code_text).strip().upper()
    if (not code.startswith("VP") or len(code) < 6
            or any(character not in "0123456789" for character in code[2:])):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    if any(str(tx[0]).upper() == code for tx in book):
        raise ValueError(f"Mã {code} đã có trong sổ")

    amount_digits = str(amount_text).strip()
    if (not amount_digits
            or any(character not in "0123456789" for character in amount_digits)):
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(amount_digits)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    transaction = [code, amount]
    book.append(transaction)
    return transaction

def summary(book):
    """(số giao dịch, tổng tiền)."""
    return len(book), sum(tx[1] for tx in book)

def reconcile_v1(system, bank):
    system_only = []
    bank_only = []
    amount_mismatches = []

    for system_tx in system:
        matching_bank_tx = None
        for bank_tx in bank:
            if system_tx[0] == bank_tx[0]:
                matching_bank_tx = bank_tx
                break
        if matching_bank_tx is None:
            system_only.append(system_tx[0])
        elif system_tx[1] != matching_bank_tx[1]:
            amount_mismatches.append(
                (system_tx[0], system_tx[1], matching_bank_tx[1])
            )

    for bank_tx in bank:
        found_in_system = False
        for system_tx in system:
            if bank_tx[0] == system_tx[0]:
                found_in_system = True
                break
        if not found_in_system:
            bank_only.append(bank_tx[0])

    return (
        sorted(system_only),
        sorted(bank_only),
        sorted(amount_mismatches),
    )

def reconcile_v2(system, bank):
    sorted_system = sorted(system, key=lambda tx: tx[0])
    sorted_bank = sorted(bank, key=lambda tx: tx[0])
    system_only = []
    bank_only = []
    amount_mismatches = []
    system_index = 0
    bank_index = 0

    while system_index < len(sorted_system) and bank_index < len(sorted_bank):
        system_tx = sorted_system[system_index]
        bank_tx = sorted_bank[bank_index]

        if system_tx[0] < bank_tx[0]:
            system_only.append(system_tx[0])
            system_index += 1
        elif bank_tx[0] < system_tx[0]:
            bank_only.append(bank_tx[0])
            bank_index += 1
        else:
            if system_tx[1] != bank_tx[1]:
                amount_mismatches.append(
                    (system_tx[0], system_tx[1], bank_tx[1])
                )
            system_index += 1
            bank_index += 1

    # Mọi mã còn lại chỉ xuất hiện trong sổ chưa duyệt hết.
    while system_index < len(sorted_system):
        system_only.append(sorted_system[system_index][0])
        system_index += 1
    while bank_index < len(sorted_bank):
        bank_only.append(sorted_bank[bank_index][0])
        bank_index += 1

    return system_only, bank_only, amount_mismatches

def benchmark(sizes, number=1):
    if number < 1:
        raise ValueError("number phải là số nguyên dương")

    rows = []
    for size in sizes:
        system, bank = make_big_books(size)
        v1_seconds = timeit.timeit(
            lambda: reconcile_v1(system, bank), number=number
        )
        v2_seconds = timeit.timeit(
            lambda: reconcile_v2(system, bank), number=number
        )
        rows.append((size, v1_seconds * 1000 / number, v2_seconds * 1000 / number))
    return rows
