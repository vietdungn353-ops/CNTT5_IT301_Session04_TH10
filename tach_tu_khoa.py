"""Nghiệp vụ tách chuỗi tìm kiếm viết liền không dấu thành từ khóa, cho ô tìm kiếm của Điện Máy Xanh.

Khách hay gõ liền không dấu, ví dụ "tainghebluetooth". Hệ thống tách chuỗi thành dãy từ khóa có trong từ điển
(từ khóa là chuỗi chữ cái thường a-z). Một "cách tách" là một dãy từ khóa ghép lại đúng bằng chuỗi.
"""
import timeit
from functools import lru_cache

SAMPLE_KEYWORDS = ["tai", "nghe", "tainghe", "blue", "tooth", "bluetooth", "sac", "du", "phong", "duphong",
                   "sacduphong", "khong", "day", "khongday", "loa", "may", "tinh", "maytinh"]


def make_keywords():
    """Có sẵn. Trả về bản sao từ điển mẫu."""
    return SAMPLE_KEYWORDS[:]


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng, đổi chữ thường; chuỗi rỗng hoặc có ký tự ngoài a-z báo ValueError."""
    text = "".join(text.split()).lower()
    if not text or not all("a" <= ch <= "z" for ch in text):
        raise ValueError("Chuỗi chỉ được gồm chữ cái a-z không dấu")
    return text


def count_slow(text, keywords):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Số cách tách text thành dãy từ khóa trong keywords."""
    if text == "":
        return 1
    total = 0
    for word in keywords:
        if text.startswith(word):
            total += count_slow(text[len(word):], keywords)
    return total


def count_fast(text, keywords):
    """Cùng kết quả với count_slow; chuỗi 300 ký tự trong 1 giây. Không gọi count_slow, không làm đổi keywords."""
    n = len(text)

    # Nhớ kết quả theo từng vị trí pos trong chuỗi để mỗi vị trí chỉ tính 1 lần -> O(n * m).
    @lru_cache(maxsize=None)
    def solve(pos):
        if pos == n:
            return 1
        total = 0
        for word in keywords:
            if word and text.startswith(word, pos):
                total += solve(pos + len(word))
        return total

    return solve(0)


def best_split(text, keywords):
    """Cách tách ít từ khóa nhất (list từ khóa); nhiều cách cùng số từ thì lấy cách nhỏ nhất khi so sánh hai list
    (so từng từ theo thứ tự chữ cái); không tách được trả None. Chuỗi 300 ký tự trong 1 giây."""
    n = len(text)

    # Lưu tuple tách tối ưu cho đoạn text[pos:]; ưu tiên ít từ hơn rồi đến thứ tự chữ cái nhỏ hơn.
    @lru_cache(maxsize=None)
    def solve(pos):
        if pos == n:
            return ()
        best = None
        for word in keywords:
            if word and text.startswith(word, pos):
                rest = solve(pos + len(word))
                if rest is not None:
                    candidate = (word,) + rest
                    if best is None or len(candidate) < len(best) or (len(candidate) == len(best) and candidate < best):
                        best = candidate
        return best

    ans = solve(0)
    if ans is None:
        return None
    return list(ans)


def add_keyword(keywords, text):
    """Thêm từ khóa (chữ thường a-z, 2 đến 20 ký tự, chưa có) vào cuối từ điển, trả về từ khóa. Lỗi (từ điển giữ nguyên):
    "Từ khóa phải gồm 2 đến 20 chữ cái a-z", "Từ khóa <từ> đã có"."""
    word = text.strip().lower()
    if not (2 <= len(word) <= 20) or not all("a" <= ch <= "z" for ch in word):
        raise ValueError("Từ khóa phải gồm 2 đến 20 chữ cái a-z")
    if word in keywords:
        raise ValueError(f"Từ khóa {word} đã có")
    keywords.append(word)
    return word


def benchmark(repeats, number=1):
    """Với từng k trong repeats, chuỗi là "sacduphong" lặp k lần, từ điển mẫu: đo bằng timeit một lần count_slow và count_fast (ms).
    Trả về list bộ (k, ms bản cũ, ms bản mới)."""
    keywords = make_keywords()
    rows = []
    for k in repeats:
        text = "sacduphong" * k
        ms_slow = timeit.timeit(lambda: count_slow(text, keywords), number=number) * 1000 / number
        ms_fast = timeit.timeit(lambda: count_fast(text, keywords), number=number) * 1000 / number
        rows.append((k, ms_slow, ms_fast))
    return rows
