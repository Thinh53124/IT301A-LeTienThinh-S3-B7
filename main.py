"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""
from doi_soat import make_books, money, add_tx, summary, reconcile_v1, reconcile_v2, benchmark

SIZES = (1000, 2000, 4000)

def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")

def print_result(result):
    system_only, bank_only, amount_mismatches = result
    system_text = ", ".join(system_only) if system_only else "(không có)"
    bank_text = ", ".join(bank_only) if bank_only else "(không có)"
    mismatch_text = "; ".join(
        f"{code} hệ thống {money(system_amount)}, ngân hàng {money(bank_amount)}"
        for code, system_amount, bank_amount in amount_mismatches
    ) if amount_mismatches else "(không có)"
    print(f"Chỉ có ở hệ thống: {system_text}")
    print(f"Chỉ có ở ngân hàng: {bank_text}")
    print(f"Lệch số tiền: {mismatch_text}")

def add_menu(system, bank):
    print("1. Sổ hệ thống  2. Sổ ngân hàng")
    choice = input("Chọn sổ (1-2): ").strip()
    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code_text = input("Nhập mã giao dịch: ")
    amount_text = input("Nhập số tiền: ")
    try:
        transaction = add_tx(book, code_text, amount_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã thêm {transaction[0]} {money(transaction[1])}. "
          f"Sổ có {len(book)} giao dịch.")

def reconcile_menu(system, bank):
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice == "1":
        result = reconcile_v1(system, bank)
    elif choice == "2":
        result = reconcile_v2(system, bank)
    else:
        print("Lựa chọn không hợp lệ.")
        return
    print_result(result)

def benchmark_menu():
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    previous_v1 = None
    previous_v2 = None
    for size, v1_ms, v2_ms in rows:
        v1_text = f"{v1_ms:.1f}"
        v2_text = f"{v2_ms:.1f}"
        if previous_v1 is not None:
            v1_text += f" (x{v1_ms / previous_v1:.1f})"
            v2_text += f" (x{v2_ms / previous_v2:.1f})"
        print(f"{size} | {v1_text} | {v2_text}")
        previous_v1 = v1_ms
        previous_v2 = v2_ms

def main():
    system, bank = make_books()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            system_count, system_total = summary(system)
            bank_count, bank_total = summary(bank)
            print(f"Hệ thống: {system_count} giao dịch, tổng {money(system_total)}")
            print(f"Ngân hàng: {bank_count} giao dịch, tổng {money(bank_total)}")
        elif choice == "2":
            add_menu(system, bank)
        elif choice == "3":
            reconcile_menu(system, bank)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")

if __name__ == "__main__":
    main()
