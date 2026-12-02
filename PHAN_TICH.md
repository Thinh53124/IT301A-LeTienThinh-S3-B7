# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output và trường hợp biên
1. Xem tóm tắt
- Input: Hai sổ giao dịch hiện tại, không cần nhập thêm.
- Output: In số lượng giao dịch và tổng tiền của mỗi sổ. Tiền được định dạng có dấu chấm phân cách hàng nghìn và hậu tố đ.
- Trường hợp biên: Nếu sổ rỗng, in 0 giao dịch, tổng 0đ.

2. Thêm giao dịch
- Input: Chọn sổ hệ thống (1) hoặc sổ ngân hàng (2), nhập mã giao dịch và số tiền.
- Output: Thêm giao dịch vào cuối sổ, sau đó in giao dịch vừa thêm và tổng số giao dịch mới.
- Trường hợp biên:
  - Mã không đúng định dạng VP + ít nhất 4 chữ số: in Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên.
  - Mã đã tồn tại trong sổ được chọn: in Lỗi: Mã <MÃ> đã có trong sổ.
  - Số tiền không phải số nguyên dương: in Lỗi: Số tiền phải là số nguyên dương.
  - Chọn sổ không hợp lệ: in Lựa chọn không hợp lệ.
  - Khi xảy ra lỗi, dữ liệu trong sổ không bị thay đổi.

3. Đối soát
- Input: Chọn giải pháp 1 hoặc giải pháp 2.
- Output: In ba nhóm giao dịch gồm chỉ có ở hệ thống, chỉ có ở ngân hàng và giao dịch lệch số tiền. Các mã giao dịch trong từng nhóm được sắp xếp tăng dần.
- Trường hợp biên:
  - Nếu một sổ rỗng, toàn bộ giao dịch của sổ còn lại thuộc nhóm chỉ có ở.
  - Nếu cả hai sổ rỗng, cả ba nhóm đều in (không có).
  - Nếu chọn giải pháp không hợp lệ, in Lựa chọn không hợp lệ.
  - Hai giải pháp không được làm thay đổi dữ liệu hoặc thứ tự giao dịch trong hai sổ.

4. Đo so sánh hai giải pháp
- Input: Không cần nhập thêm. Sử dụng các kích thước 1.000, 2.000 và 4.000 giao dịch.
- Output: In bảng thời gian thực thi trung bình mỗi lần chạy (ms) của hai giải pháp và tỉ lệ thời gian so với kích thước liền trước.
- Trường hợp biên: Mỗi kích thước sử dụng hai sổ giả lập được tạo mới. Số liệu phải được đo thực tế bằng timeit, không sử dụng số liệu minh họa trong đề.

5. Thoát
- Input: Chọn chức năng 5.
- Output: In Đã lưu biên bản đối soát. Tạm biệt! và kết thúc chương trình.
- Trường hợp biên: Nếu lựa chọn chính không thuộc phạm vi 1–5 hoặc không phải số, in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. và tiếp tục hiển thị menu.

## 2. Luồng chương trình
1. Tạo hai bản sao sổ mẫu bằng `make_books()`.
2. Lặp menu chính cho đến khi người dùng chọn thoát:
   - Tóm tắt: gọi `summary()` cho từng sổ rồi in kết quả.
   - Thêm giao dịch: hỏi chọn sổ, mã và số tiền; gọi `add_tx()`. Chỉ thêm sau khi toàn bộ dữ liệu đã hợp lệ.
   - Đối soát: gọi hàm của giải pháp được chọn và in ba nhóm kết quả.
   - Đo hiệu năng: gọi `benchmark()` trên ba kích thước và tính tỉ lệ thời gian so với dòng trước.
   - Lựa chọn không hợp lệ: in đúng thông báo rồi quay lại menu.
3. Khi thoát, in thông báo tạm biệt và kết thúc.

## 3. Hai giải pháp đối soát
Kết quả hàm có dạng:
`(mã_chỉ_có_ở_hệ_thống, mã_chỉ_có_ở_ngân_hàng, [(mã, tiền_hệ_thống, tiền_ngân_hàng)])`.
Các danh sách được xếp tăng dần theo mã.

1. Dò từng sổ
Với mỗi giao dịch trong sổ hệ thống, quét sổ ngân hàng để tìm mã tương ứng; sau đó quét sổ hệ thống cho từng giao dịch ngân hàng để tìm các mã chỉ có ở ngân hàng. Ghi nhận khoản tiền khác nhau khi thấy mã chung. Đây là cách trực tiếp, dễ hiểu, nhưng tốn thời gian khi sổ lớn.

|   Mã   | Sổ hệ thống | Sổ ngân hàng |      Kết quả       |
|--------|-------------|--------------|--------------------|
| VP1001 |   150.000đ  |   150.000đ   |        Khớp        |
| VP1002 | 2.300.000đ  |  2.300.000đ  |        Khớp        |
| VP1003 |   89.000đ   |    98.000đ   |      Lệch tiền     |
| VP1004 |   -------   |    45.000đ   | Chỉ có ở ngân hàng |
| VP1005 |  560.000đ   | -----------— | Chỉ có ở hệ thống  |
| VP1006 |  1.200.000đ |  1.200.000đ  |        Khớp        |

cho mỗi giao dịch hệ thống:
    tìm mã đó bằng cách quét sổ ngân hàng
    nếu không tìm thấy: thêm mã vào chỉ_có_ở_hệ_thống
    nếu tìm thấy nhưng tiền khác: thêm thông tin vào lệch_tiền
cho mỗi giao dịch ngân hàng:
    quét sổ hệ thống
    nếu không tìm thấy mã: thêm vào chỉ_có_ở_ngân_hàng
sắp xếp ba danh sách theo mã
trả về ba danh sách

2. Sắp xếp và hai con trỏ
Tạo bản sao đã sắp xếp của từng sổ, rồi duyệt đồng thời bằng hai chỉ số. Mã nhỏ hơn ở một phía chỉ có trong sổ đó; mã bằng nhau là giao dịch chung và chỉ cần so tiền. Sau khi một sổ hết, phần còn lại của sổ kia đều là giao dịch chỉ có ở đó. Không dùng dict, set hoặc collections; sắp xếp bản sao để không làm đổi dữ liệu kiểm toán.

Sau khi sắp xếp, cả hai sổ đi theo thứ tự `VP1001, VP1002, VP1003, VP1004, VP1005, VP1006`. Hai con trỏ lần lượt bỏ qua `VP1004` chỉ có ở ngân hàng và `VP1005` chỉ có ở hệ thống; tại `VP1003` ghi nhận `89.000đ` so với `98.000đ`.

hệ_thống_mới = bản sao hệ thống sắp xếp theo mã
ngân_hàng_mới = bản sao ngân hàng sắp xếp theo mã
i = j = 0
trong khi cả hai con trỏ còn phần tử:
    nếu mã hệ thống nhỏ hơn: ghi vào chỉ_có_ở_hệ_thống, tăng i
    nếu mã ngân hàng nhỏ hơn: ghi vào chỉ_có_ở_ngân_hàng, tăng j
    nếu hai mã bằng nhau:
        nếu tiền khác: ghi thông tin lệch_tiền
        tăng cả i và j
thêm phần còn lại của sổ chưa duyệt vào nhóm chỉ có ở sổ đó
trả về ba danh sách (đã theo thứ tự mã)

## 4. So sánh và đo hiệu năng
Ký hiệu `n` và `m` là số giao dịch của hai sổ. Bộ nhớ phụ dưới đây tính cả bản sao và các danh sách kết quả.

| Tiêu chí | Giải pháp 1: dò lồng nhau | Giải pháp 2: sắp xếp, hai con trỏ |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n × m)`; đo ở bảng dưới | `O(n log n + m log m)`; đo ở bảng dưới |
| Bộ nhớ phụ | `O(n + m)` cho kết quả; thao tác tìm kiếm dùng `O(1)` | `O(n + m)` cho hai bản sao và kết quả |
| Độ dễ đọc | Rất trực quan, gần với cách dò thủ công | Dễ theo dõi nếu hiểu sắp xếp và hai con trỏ |
| Dễ bảo trì | Ít bước, dễ sửa; cần cẩn trọng khi thêm loại so khớp mới | Luồng so sánh rõ ràng; phải giữ invariant hai con trỏ và xử lý phần dư |
| Phù hợp bối cảnh | Phù hợp dữ liệu nhỏ hoặc minh họa thuật toán cơ bản; chậm khi tăng quy mô | Phù hợp sổ lớn và ngày sale; không dùng cấu trúc dữ liệu ngoài nội dung bài học |

Số đo dùng `benchmark((1000, 2000, 4000))`, `timeit` một lần cho mỗi giải pháp/kích thước, trên Windows với Python 3.15.2. Số liệu là mili giây; tốc độ thực tế có thể dao động theo tải máy.

|   n   | Giải pháp 1 (ms) | So với n trước | Giải pháp 2 (ms) | So với n trước |
|-------|------------------|----------------|------------------|----------------|
| 1.000 |       17.2       | -------------— |       0.3        | -------------— |
| 2.000 |       69.3       |       x4.0     |       0.9        |      x2.6      |
| 4.000 |      284.2       |       x4.1     |       1.9        |      x2.1      |

Dùng giải pháp 2 khi đối soát ngày sale. Khi kích thước tăng gấp đôi, số đo giải pháp 1 xấp xỉ tăng gấp bốn, còn giải pháp 2 tăng thấp hơn nhiều nhờ sắp xếp rồi quét tuyến tính. Bộ kiểm tra cũng xác nhận giải pháp 2 xử lý được 100.000 giao dịch trong giới hạn 2 giây trên môi trường chạy hiện tại. Giải pháp 1 vẫn hữu ích làm mốc dễ hiểu để so sánh và kiểm chứng kết quả. 