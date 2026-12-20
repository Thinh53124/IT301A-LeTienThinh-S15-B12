"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""

import threading


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # Tra cứu mã và cặp đã dùng trung bình O(1) nhờ dict và set.
        self._remaining_uses = {}
        self._used_pairs = set()
        self._lock = threading.Lock()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        normalized_code = normalize(code)
        with self._lock:
            if normalized_code in self._remaining_uses:
                return "Mã đã tồn tại: %s" % normalized_code
            if max_uses < 1:
                return "Số lượt không hợp lệ: %s" % max_uses
            self._remaining_uses[normalized_code] = max_uses
        return "Đã thêm mã %s (%s lượt)" % (normalized_code, max_uses)

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        normalized_customer = normalize(customer)
        normalized_code = normalize(code)
        used_pair = (normalized_customer, normalized_code)

        # Giữ kiểm tra và cập nhật trong cùng khóa để không bán vượt lượt khi gọi đồng thời.
        with self._lock:
            if normalized_code not in self._remaining_uses:
                return "Mã không tồn tại: %s" % normalized_code
            if used_pair in self._used_pairs:
                return "%s đã dùng mã %s" % (normalized_customer, normalized_code)
            if self._remaining_uses[normalized_code] == 0:
                return "Mã %s đã hết lượt" % normalized_code

            self._remaining_uses[normalized_code] -= 1
            self._used_pairs.add(used_pair)
            remaining_uses = self._remaining_uses[normalized_code]

        return "Áp dụng %s cho %s (còn %s lượt)" % (
            normalized_code,
            normalized_customer,
            remaining_uses,
        )

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        normalized_code = normalize(code)
        with self._lock:
            return self._remaining_uses.get(normalized_code, -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
