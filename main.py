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
    """In ba nhóm kết quả đối soát; nhóm rỗng in "(không có)"."""
    only_system, only_bank, different = result
    if only_system:
        print("Chỉ có ở hệ thống: " + ", ".join(only_system))
    else:
        print("Chỉ có ở hệ thống: (không có)")
    if only_bank:
        print("Chỉ có ở ngân hàng: " + ", ".join(only_bank))
    else:
        print("Chỉ có ở ngân hàng: (không có)")
    if different:
        parts = []
        for code, sys_amount, bank_amount in different:
            parts.append(f"{code} hệ thống {money(sys_amount)}, ngân hàng {money(bank_amount)}")
        print("Lệch số tiền: " + "; ".join(parts))
    else:
        print("Lệch số tiền: (không có)")


def add_menu(system, bank):
    """Chức năng 2, menu phụ: 1 sổ hệ thống, 2 sao kê ngân hàng; hỏi mã và số tiền."""
    print("1. Sổ hệ thống  2. Sao kê ngân hàng")
    choice = input("Chọn sổ: ").strip()
    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return
    code_text = input("Mã giao dịch: ")
    amount_text = input("Số tiền (đồng): ")
    try:
        tx = add_tx(book, code_text, amount_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã thêm {tx[0]} {money(tx[1])}. Sổ có {len(book)} giao dịch.")


def reconcile_menu(system, bank):
    """Chức năng 3, menu phụ: chọn giải pháp 1 hoặc 2 rồi in kết quả."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice == "1":
        print_result(reconcile_v1(system, bank))
    elif choice == "2":
        print_result(reconcile_v2(system, bank))
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    previous1 = None
    previous2 = None
    for n, ms1, ms2 in benchmark(SIZES):
        text1 = f"{ms1:.1f}"
        text2 = f"{ms2:.1f}"
        if previous1 is not None:          # từ dòng thứ hai: thêm số lần so với dòng trên
            text1 += f" (x{ms1 / previous1:.1f})"
            text2 += f" (x{ms2 / previous2:.1f})"
        print(f"{n} | {text1} | {text2}")
        previous1 = ms1
        previous2 = ms2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    system, bank = make_books()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:                   # hết dữ liệu nhập thì thoát gọn
            choice = "5"
        if choice == "1":
            count, total = summary(system)
            print(f"Hệ thống: {count} giao dịch, tổng {money(total)}")
            count, total = summary(bank)
            print(f"Ngân hàng: {count} giao dịch, tổng {money(total)}")
        elif choice == "2":
            add_menu(system, bank)
        elif choice == "3":
            reconcile_menu(system, bank)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
