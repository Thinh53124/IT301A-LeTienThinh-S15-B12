# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Phân tích Input / Output
Các phương thức nhận mã và khách hàng dạng chuỗi. `max_uses` là số nguyên; các phương thức chuẩn hóa chuỗi bằng `normalize` trước khi tra cứu hoặc lưu dữ liệu.

### `normalize(text)`
- Đầu vào: `text: str`.
- Kết quả thông thường: trả chuỗi đã bỏ khoảng trắng hai đầu và đổi thành chữ hoa.
- Trường hợp biên: đầu vào theo yêu cầu là chuỗi; không hỗ trợ kiểu dữ liệu khác `str`.

### `add_code(code, max_uses)`
- Đầu vào: `code: str`, `max_uses: int`.
- Kết quả thông thường: thêm mã đã chuẩn hóa và trả `Đã thêm mã XANH50 (2 lượt)`.
- Trường hợp mã đã tồn tại (không phân biệt hoa thường/khoảng trắng): trả `Mã đã tồn tại: XANH50`.
- Trường hợp `max_uses < 1`: trả `Số lượt không hợp lệ: 0`.
- Mã trùng được kiểm tra trước số lượt không hợp lệ; mọi trường hợp bị từ chối đều không thay đổi dữ liệu.

### `use(customer, code)`
- Đầu vào: `customer: str`, `code: str`.
- Kết quả thông thường: nếu thành công, trả `Áp dụng XANH50 cho KH001 (còn 1 lượt)`, giảm một lượt và ghi cặp khách-mã vào tập đã dùng.
- Trường hợp mã không tồn tại: trả `Mã không tồn tại: TET2026`.
- Trường hợp khách đã dùng cặp này: trả `KH001 đã dùng mã XANH50`.
- Trường hợp mã đã hết lượt: trả `Mã XANH50 đã hết lượt`.
- Các điều kiện được kiểm tra theo thứ tự trên; yêu cầu bị từ chối không thay đổi số lượt hoặc tập đã dùng.

### `remaining(code)`
- Đầu vào: `code: str`.
- Kết quả thông thường: trả số lượt còn lại dạng `int`.
- Trường hợp mã chưa được thêm: trả `-1`.
- Mã viết chữ thường hoặc có khoảng trắng vẫn tra đúng mã sau khi chuẩn hóa.

## 2. Thiết kế dữ liệu
- `_remaining_uses` là `dict` ánh xạ mã đã chuẩn hóa đến số lượt còn lại. Tra cứu, thêm và cập nhật trung bình O(1).
- `_used_pairs` là `set` chứa các tuple `(khách_đã_chuẩn_hóa, mã_đã_chuẩn_hóa)`. Kiểm tra khách đã dùng mã đó và thêm cặp đều trung bình O(1).
- Dùng tuple để hai thành phần là một khóa có cấu trúc, so sánh theo đúng cả khách lẫn mã và không bị nhập nhằng do ký tự phân cách khi ghép thành chuỗi. Vì mã nằm trong khóa, một khách có thể dùng những mã khác nhau, nhưng không thể dùng lại cùng mã.
- Một `threading.Lock` bao quanh thao tác kiểm tra và cập nhật của mỗi phương thức. Trong `use`, việc kiểm tra lượt, trừ lượt và ghi cặp được thực hiện như một thao tác nguyên tử khi có yêu cầu đồng thời. Khóa không làm thay đổi thông báo hay thứ tự nghiệp vụ.

## 3. Chạy tay kịch bản chính
Tệp chạy thử có năm lệnh `use`, dù yêu cầu gọi là sáu. Bảng dưới giữ nguyên năm lệnh đó và thêm lệnh thứ sáu `use("KH002", "XANH50")` để hoàn tất yêu cầu chạy tay; đây là lệnh bổ sung trong bảng, không thêm vào phần chạy thử chính.

1. Lệnh `use("KH001", "XANH50")`: còn 1 lượt. Tập đã dùng là `{("KH001", "XANH50")}`. Thông báo: `Áp dụng XANH50 cho KH001 (còn 1 lượt)`.
2. Lệnh `use("kh001", " xanh50")`: còn 1 lượt. Tập đã dùng vẫn là `{("KH001", "XANH50")}`. Thông báo: `KH001 đã dùng mã XANH50`.
3. Lệnh `use("KH002", "XANH50")`: còn 0 lượt. Tập đã dùng là `{("KH001", "XANH50"), ("KH002", "XANH50")}`. Thông báo: `Áp dụng XANH50 cho KH002 (còn 0 lượt)`.
4. Lệnh `use("KH003", "XANH50")`: còn 0 lượt. Tập đã dùng không đổi: `{("KH001", "XANH50"), ("KH002", "XANH50")}`. Thông báo: `Mã XANH50 đã hết lượt`.
5. Lệnh `use("KH003", "TET2026")`: XANH50 còn 0 lượt. Tập đã dùng không đổi: `{("KH001", "XANH50"), ("KH002", "XANH50")}`. Thông báo: `Mã không tồn tại: TET2026`.
6. Lệnh bổ sung `use("KH002", "XANH50")`: XANH50 còn 0 lượt. Tập đã dùng không đổi: `{("KH001", "XANH50"), ("KH002", "XANH50")}`. Thông báo: `KH002 đã dùng mã XANH50`.

## 4. Ảnh hưởng của thứ tự kiểm tra
Đặc tả yêu cầu kiểm tra khách đã dùng trước khi kiểm tra hết lượt. Ví dụ mã `A` có một lượt: `KH1` dùng thành công và làm mã hết lượt; nếu `KH1` gửi lại `A`, thông báo phải là `KH1 đã dùng mã A`. Nếu đổi thứ tự hai kiểm tra, yêu cầu đó sẽ trả `Mã A đã hết lượt`, sai lý do từ chối theo thứ tự nghiệp vụ.

## 5. Ước lượng nếu dùng list
Trong bài test 100.000 yêu cầu, 60.000 khách đầu tiên dùng thành công và được đưa vào list. 20.000 khách kế tiếp chưa dùng mã nhưng list đã có 60.000 khách; 20.000 yêu cầu cuối lặp lại các khách từ lần đầu. Nếu kiểm tra trùng bằng cách quét list từ đầu:

Ước lượng theo từng nhóm:
- Lần đầu của 60.000 khách được nhận: 60.000 yêu cầu, trung bình 29.999,5 phép so sánh mỗi yêu cầu, tổng cộng 1.799.970.000 phép so sánh.
- 20.000 khách mới sau khi hết lượt: 20.000 yêu cầu, 60.000 phép so sánh mỗi yêu cầu, tổng cộng 1.200.000.000 phép so sánh.
- 20.000 lượt lặp lại của các khách đầu tiên: 20.000 yêu cầu, trung bình 10.000,5 phép so sánh mỗi yêu cầu, tổng cộng 200.010.000 phép so sánh.
- Tổng ước lượng cho 100.000 yêu cầu: 3.199.980.000 phép so sánh.

Đây là ước lượng cho thứ tự dữ liệu trong test và cách tìm tuyến tính thông thường; trường hợp xấu hơn có thể gần 6 tỷ so sánh (100.000 lần quét list dài 60.000). `set` tránh quét tuyến tính bằng phép tra cứu băm trung bình O(1).

## 6. Kịch bản riêng: ba khách, mã hai lượt, có khách dùng lại
Dự đoán trước khi chạy: thêm `TET` với hai lượt; `KH001` và `KH002` nhận hai lượt; `KH001` dùng lại phải bị từ chối vì đã dùng, dù mã đã hết lượt; sau đó `KH003` bị từ chối vì hết lượt. Đối chiếu kết quả chạy thật:
1. Lệnh `use("KH001", "TET")`: dự đoán `Áp dụng TET cho KH001 (còn 1 lượt)`; kết quả chạy thật là `Áp dụng TET cho KH001 (còn 1 lượt)`.
2. Lệnh `use("KH002", "TET")`: dự đoán `Áp dụng TET cho KH002 (còn 0 lượt)`; kết quả chạy thật là `Áp dụng TET cho KH002 (còn 0 lượt)`.
3. Lệnh `use("kh001", " tet ")`: dự đoán `KH001 đã dùng mã TET`; kết quả chạy thật là `KH001 đã dùng mã TET`.
4. Lệnh `use("KH003", "TET")`: dự đoán `Mã TET đã hết lượt`; kết quả chạy thật là `Mã TET đã hết lượt`.

Kết quả cuối: còn 0 lượt; chỉ có `("KH001", "TET")` và `("KH002", "TET")` trong tập đã dùng.

## 7. Bộ dữ liệu thử và kết quả
Các kết quả mong đợi được tính theo trạng thái ban đầu mới cho từng dòng. Kết quả thực tế được chạy bằng `luot_dung_ma.py`; dòng tải Tết dùng đúng 100.000 yêu cầu như test có sẵn.

1. **Bẫy 4 — thêm trùng và số lượt không hợp lệ.** Đầu vào: `add_code("XANH50", 2)`, `add_code(" xanh50 ", 9)`, `add_code("ZERO", 0)`, rồi xem lượt hai mã. Mong đợi: thêm XANH50; báo mã trùng; báo lượt 0 không hợp lệ; XANH50 còn 2, ZERO trả -1. Kết quả chạy thật: đúng như mong đợi.
2. **Bẫy 1 và 3 — khách dùng lại, chuẩn hóa chữ và khoảng trắng.** Đầu vào: dùng `A` với `KH001`, rồi dùng lại bằng `kh001` và ` a `. Mong đợi: lần đầu thành công; lần hai báo `KH001 đã dùng mã A`; mã ban đầu có 3 lượt thì còn 2. Kết quả chạy thật: đúng như mong đợi.
3. **Bẫy 1 — cùng khách dùng mã khác.** Đầu vào: cùng khách `KH1` lần lượt dùng `A` và `B`. Mong đợi: cả hai thành công; mỗi mã ban đầu có 2 lượt thì còn 1. Kết quả chạy thật: cả hai thành công; A còn 1, B còn 1.
4. **Bẫy 2 — hết lượt.** Đầu vào: mã `A` có 1 lượt; hai khách khác nhau lần lượt dùng. Mong đợi: lần đầu thành công, lần hai báo hết lượt; còn 0, không âm. Kết quả chạy thật: đúng như mong đợi.
5. **Bẫy 1, 2 và thứ tự kiểm tra.** Đầu vào: `KH1` dùng mã A có 1 lượt, rồi dùng lại A. Mong đợi: lần hai báo khách đã dùng (ưu tiên hơn hết lượt); số lượt giữ nguyên 0. Kết quả chạy thật: lần hai báo `KH1 đã dùng mã A`; số lượt là 0.
6. **Bẫy 5 — tải Tết.** Đầu vào: 100.000 yêu cầu, 80.000 khách, mã TET có 60.000 lượt. Mong đợi: 60.000 thành công, 20.000 trùng khách, 20.000 hết lượt, còn 0. Kết quả chạy thật: đúng số lượng trên; test giới hạn 2 giây đạt.
7. **Mã không tồn tại và không đổi dữ liệu.** Đầu vào: `use("KH1", "MISSING")` khi A có 2 lượt, sau đó dùng A. Mong đợi: báo mã không tồn tại, A vẫn còn 2; dùng A sau đó thành công và còn 1. Kết quả chạy thật: `Mã không tồn tại: MISSING`, A vẫn còn 2; lần dùng A thành công và còn 1.

## 8. Độ phức tạp
Gọi `m` là số mã được lưu, `s` là số cặp khách-mã dùng thành công, `c` là độ dài mã và `u` là độ dài mã khách. Các phép toán `dict`/`set` là O(1) trung bình theo số phần tử; chuẩn hóa và tính băm chuỗi còn phụ thuộc độ dài khóa.

**`normalize(text)`** có thời gian O(n) và bộ nhớ phụ O(n), vì `strip` và `upper` cần đọc chuỗi, đồng thời chuỗi kết quả có thể chiếm bộ nhớ theo độ dài `n`.

**`PromoBook.__init__()`** có thời gian O(1) và bộ nhớ phụ O(1), để khởi tạo một `dict`, một `set` và một khóa.

**`add_code(code, max_uses)`** có thời gian O(c) + O(1) trung bình. Bộ nhớ phụ O(1) cho mỗi mã được thêm, ngoài chuỗi mã lưu trữ. Chuẩn hóa và tính băm mã mất O(c); kiểm tra và ghi `dict` trung bình O(1).

**`use(customer, code)`** có thời gian O(u + c) + O(1) trung bình. Bộ nhớ phụ O(1) cho mỗi cặp thành công, ngoài chuỗi khóa lưu trữ. Chuẩn hóa và băm khóa phụ thuộc độ dài; tra `dict`, tra và thêm `set` trung bình O(1). Khóa đồng bộ hóa mất O(1) trung bình mỗi lần gọi.

**`remaining(code)`** có thời gian O(c) + O(1) trung bình. Bộ nhớ phụ O(c) tạm thời cho chuỗi chuẩn hóa. Chuẩn hóa và tính băm mã phụ thuộc độ dài; tra `dict` trung bình O(1).

**Toàn bộ sổ mã** dùng O(m + s) bộ nhớ: lưu một mục cho mỗi mã và một tuple cho mỗi cặp khách-mã áp dụng thành công.

Các giới hạn O(1) của bảng băm là trung bình; trường hợp va chạm băm bất lợi có thể chậm hơn.
