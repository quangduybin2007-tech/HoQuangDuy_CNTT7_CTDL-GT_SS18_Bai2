"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                items = schedule.snapshot()
                if not items:
                    print("Không còn lịch hẹn")
                for i, (time, code) in enumerate(items, 1):
                    print(f"{i}. {time} | {code}")
            elif choice == "2":
                code = input("Mã hẹn: ")
                time = input("Giờ khám (HH:MM): ")
                rank = schedule.add(code, time)
                print(f"Đã thêm, đứng thứ {rank} trong lịch")
            elif choice == "3":
                time, code = schedule.pop_next()
                print(f"Mời bệnh nhân {code} (hẹn {time})")
            elif choice == "4":
                print("1. Giải pháp 1")
                print("2. Giải pháp 2")
                which = input("Chọn giải pháp (1-2): ").strip()
                schedule = switch(schedule, which)
                print(f"Đang dùng giải pháp {which}")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, v1_ms, v2_ms in benchmark():
                    print(f"{n} | {v1_ms:.2f} | {v2_ms:.2f}")
            elif choice == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break


if __name__ == "__main__":
    main()
