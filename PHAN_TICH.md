# Phân tích và thiết kế: tách chuỗi tìm kiếm Điện Máy Xanh

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tách chuỗi tìm kiếm | Chuỗi (`str`), chuẩn hóa bằng `normalize` | `Có <k> cách tách. Gợi ý: <từ> <từ> ...` | Bẫy 2 (không tách được): `Không tách được: có đoạn chưa có trong từ điển.`; Bẫy 4 (cùng số từ): lấy list nhỏ hơn theo chữ cái (`a bab`); Bẫy 5 (ký tự ngoài `a-z` / rỗng): `Lỗi: Chuỗi chỉ được gồm chữ cái a-z không dấu` |
| 2. Thêm từ khóa | Từ khóa (`str`, `2..20` chữ `a-z`) | `Đã thêm <từ>. Từ điển có <n> từ.` | Bẫy 5 (sai dạng / đã có): `Lỗi: Từ khóa phải gồm 2 đến 20 chữ cái a-z` hoặc `Lỗi: Từ khóa <từ> đã có` |
| 3. Xem từ điển | Không có | Các từ khóa xếp theo chữ cái, cách nhau bởi `, ` | Không có |
| 4. Đo so sánh | Không có | Bảng `số lần lặp \| bản cũ (ms) \| bản mới (ms)` với `6, 8, 10` | Không có |
| 5. Thoát | Chọn `5` (hoặc số khác `1-5`) | `Đã lưu từ điển. Tạm biệt!` và dừng | Bẫy 5 (menu sai): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

- **Luồng chương trình:** Khởi tạo `keywords = make_keywords()` -> lặp `while True` in menu, đọc lựa chọn `1-5` -> gọi chức năng tương ứng (chuẩn hóa đầu vào, bắt `ValueError` in `Lỗi: ...`), chọn `5` thì thoát.

## 2. Phân tích count_slow

Cây lời gọi `count_slow("sacduphong", ...)`:
```text
"sacduphong"
 ├── "sac" -> "duphong"
 │            ├── "du" -> "phong" -> "phong" -> "" (1)
 │            └── "duphong" -> "" (1)
 └── "sacduphong" -> "" (1)
```

| Số lần lặp k | Số lời gọi bản cũ |
|---|---|
| 1 | 6 |
| 2 | 21 |
| k | `(5 × 3^k - 3) / 2` (`O(3^k)`) |

- **Lời gọi bị lặp lại:** Khi `k >= 2`, có 3 nhánh cùng dẫn về bài toán con `"sacduphong" * (k - 1)` nên chuỗi con ở phía sau bị tính lặp đi lặp lại theo cấp số nhân (`3^k`).

## 3. Thiết kế count_fast, best_split và số đo
- **Thiết kế:** Dùng đệ quy theo chỉ số vị trí `pos` (`0..n`) kết hợp `@lru_cache(maxsize=None)`:
  - `count_fast`: `solve(pos)` trả về tổng số cách tách đoạn `text[pos:]`.
  - `best_split`: `solve(pos)` trả về tuple ít từ nhất cho `text[pos:]` (cùng số từ thì so sánh tuple theo thứ tự chữ cái).
- **Mỗi vị trí được tính mấy lần:** Nhờ `@lru_cache`, mỗi vị trí `pos` trong `n + 1` vị trí chỉ được tính đúng **1 lần**.
- **Big-O (theo độ dài chuỗi `n` và số từ khóa `m`):** Thời gian `O(n · m)` (với `best_split` thêm phần ghép tuple tối đa `O(n)` ở mỗi vị trí nên `O(n · m + n²)` trong trường hợp xấu nhất); bộ nhớ phụ `O(n)` (hoặc `O(n²)` lưu kết quả trong `best_split`).

Phiên bản Python, máy đo: Python 3.14.5, Windows

| Số lần lặp | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 6 | 0.57 | 0.05 |
| 8 | 4.89 | 0.04 |
| 10 | 44.05 | 0.07 |

## Nghiên cứu mở rộng

`lru_cache: cache_info, maxsize, hashable`:
- `cache_info()` trả về `(hits, misses, maxsize, currsize)`: `hits` là số lần lấy lại từ cache, `misses` là số lần phải tính mới.
- `maxsize` giới hạn số kết quả được giữ trong cache (`None` là không giới hạn; nếu đặt nhỏ sẽ xóa bớt mục ít dùng gần đây nhất theo kiểu LRU).
- Tham số của hàm dùng `@lru_cache` phải **băm được (hashable)** như `str`, `int`, `tuple` vì cache lưu trong bảng băm (`dict`); truyền `list` sẽ báo `TypeError: unhashable type: 'list'`.
- Bộ nhớ của cache tăng theo số trạng thái phân biệt được lưu (`currsize`), cần xóa hoặc giới hạn nếu hàm chạy trên rất nhiều đầu vào khác nhau.

Kết quả `nghien_cuu.py`:
- Truyền `list` từ khóa báo lỗi `TypeError: unhashable type: 'list'`; đổi sang `tuple` thì chạy bình thường.
- Với `sacduphong` lặp `10` lần (`maxsize=None`): `cache_info()` là `CacheInfo(hits=20, misses=31, maxsize=None, currsize=31)`.
- So thời gian `maxsize=None` với `maxsize=2`: trên `sacduphong*10` cả hai đều ~`0.08 ms` (do thứ tự duyệt sâu chỉ cần 2 trạng thái gần nhất), còn trên chuỗi nhiều nhánh chồng lấn `abab*5` (`a, b, ab, ba, aba, bab`) thì `maxsize=None` mất `0.042 ms` (`misses=21`), trong khi `maxsize=2` bị đẩy mất cache liên tục nên tốn `34.170 ms` (`misses=39.472`, chậm hơn hàng trăm lần).

Nguồn đã đọc:

1. Python Software Foundation — `functools.lru_cache`: https://docs.python.org/3/library/functools.html#functools.lru_cache
2. Python Glossary — *hashable*: https://docs.python.org/3/glossary.html#term-hashable
