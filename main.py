"""Chương trình menu dòng lệnh tách chuỗi tìm kiếm Điện Máy Xanh. Chạy: python main.py"""
from tach_tu_khoa import make_keywords, normalize, count_fast, best_split, add_keyword, benchmark

REPEATS = (6, 8, 10)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ĐIỆN MÁY XANH - TÁCH CHUỖI TÌM KIẾM =====")
    print("1. Tách chuỗi tìm kiếm")
    print("2. Thêm từ khóa")
    print("3. Xem từ điển")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    keywords = make_keywords()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            try:
                text = normalize(input("Chuỗi tìm kiếm: "))
                ways = count_fast(text, keywords)
                split = best_split(text, keywords)
                if split is None:
                    print("Không tách được: có đoạn chưa có trong từ điển.")
                else:
                    print(f"Có {ways} cách tách. Gợi ý: {' '.join(split)}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "2":
            try:
                word = add_keyword(keywords, input("Từ khóa mới: "))
                print(f"Đã thêm {word}. Từ điển có {len(keywords)} từ.")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "3":
            print(", ".join(sorted(keywords)))
        elif choice == "4":
            rows = benchmark(REPEATS)
            print("số lần lặp | bản cũ (ms) | bản mới (ms)")
            for k, t1, t2 in rows:
                print(f"{k} | {t1:.1f} | {t2:.2f}")
        elif choice == "5":
            print("Đã lưu từ điển. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
