"""Nghiên cứu mở rộng bài 10: thử @lru_cache với list vs tuple, cache_info() và maxsize."""
import timeit
from functools import lru_cache
from tach_tu_khoa import make_keywords


@lru_cache(maxsize=None)
def count_with_cache(text, keywords_tuple):
    """Đếm số cách tách với tham số tuple (hashable)."""
    if text == "":
        return 1
    total = 0
    for word in keywords_tuple:
        if word and text.startswith(word):
            total += count_with_cache(text[len(word):], keywords_tuple)
    return total


@lru_cache(maxsize=2)
def count_small_cache(text, keywords_tuple):
    """Thử với maxsize=2 để thấy cache bị tràn và chạy chậm đi."""
    if text == "":
        return 1
    total = 0
    for word in keywords_tuple:
        if word and text.startswith(word):
            total += count_small_cache(text[len(word):], keywords_tuple)
    return total


if __name__ == "__main__":
    kws_list = make_keywords()
    kws_tuple = tuple(kws_list)
    text_10 = "sacduphong" * 10

    # 1. Minh họa lỗi khi truyền list vào hàm có @lru_cache.
    try:
        count_with_cache("tai", kws_list)
    except TypeError as err:
        print("Lỗi khi truyền list:", err)

    # 2. Truyền tuple và xem cache_info() với sacduphong lặp 10 lần.
    count_with_cache.cache_clear()
    ans = count_with_cache(text_10, kws_tuple)
    print("Kết quả:", ans)
    print("cache_info (maxsize=None):", count_with_cache.cache_info())

    # 3. So sánh thời gian giữa maxsize=None và maxsize=2 trên sacduphong lặp 10 lần và chuỗi chồng lấn abab*5.
    t_none = timeit.timeit(lambda: (count_with_cache.cache_clear(), count_with_cache(text_10, kws_tuple)), number=1) * 1000
    t_two = timeit.timeit(lambda: (count_small_cache.cache_clear(), count_small_cache(text_10, kws_tuple)), number=1) * 1000
    print(f"sacduphong*10 | maxsize=None: {t_none:.3f} ms | maxsize=2: {t_two:.3f} ms")

    text_ab = "abab" * 5
    kws_ab = ("a", "b", "ab", "ba", "aba", "bab")
    t_ab_none = timeit.timeit(lambda: (count_with_cache.cache_clear(), count_with_cache(text_ab, kws_ab)), number=1) * 1000
    t_ab_two = timeit.timeit(lambda: (count_small_cache.cache_clear(), count_small_cache(text_ab, kws_ab)), number=1) * 1000
    print(f"abab*5        | maxsize=None: {t_ab_none:.3f} ms ({count_with_cache.cache_info()})")
    print(f"abab*5        | maxsize=2:    {t_ab_two:.3f} ms ({count_small_cache.cache_info()})")
