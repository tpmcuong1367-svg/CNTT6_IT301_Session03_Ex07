# Phân tích và thiết kế: đối soát VNPAY

Mỗi giao dịch là list `[mã, số tiền]`. Kết quả đối soát là bộ ba: (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, các giao dịch lệch tiền). Cả ba list xếp tăng dần theo mã.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt | Không có | `Hệ thống: 5 giao dịch, tổng 4.299.000đ` và dòng `Ngân hàng: ...` | Sổ rỗng: `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | Menu phụ `1` (hệ thống) hoặc `2` (ngân hàng) (chuỗi); mã (chuỗi, gõ thường được); số tiền (chuỗi) | `Đã thêm VP1005 560.000đ. Sổ có 6 giao dịch.` | Mã sai dạng (không phải VP + từ 4 chữ số): `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`. Mã đã có trong sổ đó: `Lỗi: Mã VP1001 đã có trong sổ`. Số tiền `0`, `-1`, `1.5`, chữ, rỗng: `Lỗi: Số tiền phải là số nguyên dương`. Menu phụ sai: `Lựa chọn không hợp lệ.` Mọi lỗi: sổ giữ nguyên |
| 3. Đối soát | Menu phụ `1` hoặc `2` chọn giải pháp (chuỗi) | Ba dòng: `Chỉ có ở hệ thống: ...`, `Chỉ có ở ngân hàng: ...`, `Lệch số tiền: VP1003 hệ thống 89.000đ, ngân hàng 98.000đ`; mã xếp tăng dần | Nhóm rỗng in `(không có)`. Một hoặc hai sổ rỗng: giao dịch của sổ còn lại vào nhóm "chỉ có ở". Hai sổ khác thứ tự vẫn đúng. Hai sổ không bị đổi. Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh | Không có | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 1000, 2000, 4000; từ dòng thứ hai có thêm `(xN.N)` so với dòng trên | Không có bẫy riêng |
| 5. Thoát | Không có | `Đã lưu biên bản đối soát. Tạm biệt!` | Không có |
| Menu chính | Chuỗi gõ vào | Chạy đúng chức năng | Sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Hàm nghiệp vụ báo lỗi bằng `ValueError`; `main.py` bắt lại và in `Lỗi: <thông báo>` nên chương trình không dừng.

## 2. Luồng chương trình

```
main:
    system, bank = make_books()
    lặp:
        in menu chính, đọc lựa chọn
        1 -> in tóm tắt của system rồi của bank
        2 -> add_menu: chọn sổ, hỏi mã và số tiền, gọi add_tx; lỗi thì in "Lỗi: ..."
        3 -> reconcile_menu: chọn giải pháp 1 hoặc 2, gọi hàm tương ứng, print_result
        4 -> benchmark_menu: in bảng thời gian
        5 -> in lời tạm biệt, dừng
        khác -> in thông báo menu chính sai

add_tx(book, code_text, amount_text):
    code = bỏ khoảng trắng, viết hoa
    code không bắt đầu bằng "VP" hoặc phần sau ít hơn 4 chữ số -> báo lỗi mã
    có giao dịch nào trong book trùng mã -> báo lỗi trùng
    amount_text không phải toàn chữ số hoặc <= 0 -> báo lỗi số tiền
    thêm [code, amount] vào cuối book
```

## 3. Hai giải pháp đối soát

Dữ liệu mẫu:

| Hệ thống | Số tiền | | Ngân hàng | Số tiền |
|---|---|---|---|---|
| VP1001 | 150.000 | | VP1006 | 1.200.000 |
| VP1002 | 2.300.000 | | VP1001 | 150.000 |
| VP1003 | 89.000 | | VP1003 | 98.000 |
| VP1005 | 560.000 | | VP1004 | 45.000 |
| VP1006 | 1.200.000 | | VP1002 | 2.300.000 |

Kết quả mong đợi: chỉ có ở hệ thống `VP1005`; chỉ có ở ngân hàng `VP1004`; lệch tiền `VP1003` (89.000 so với 98.000).

### Giải pháp 1: so từng giao dịch với cả sổ bên kia

Ý tưởng: với mỗi giao dịch của hệ thống, đi tìm mã đó trong sổ ngân hàng từ đầu đến cuối. Không thấy thì là "chỉ có ở hệ thống"; thấy mà tiền khác thì là "lệch". Sau đó làm ngược lại để tìm các mã chỉ có ở ngân hàng. Cuối cùng sắp xếp ba list.

Trên dữ liệu mẫu: VP1001 tìm trong sổ ngân hàng thấy ở vị trí 2, tiền bằng nhau; VP1003 thấy, tiền khác nên ghi lệch; VP1005 tìm hết 5 dòng không thấy nên ghi "chỉ có ở hệ thống". Làm ngược lại thì VP1004 không thấy trong sổ hệ thống.

```
for mỗi sys_tx trong system:
    tìm bank_tx trong bank có cùng mã (dừng khi thấy)
    không thấy -> thêm mã vào only_system
    thấy nhưng tiền khác -> thêm (mã, tiền hệ thống, tiền ngân hàng) vào different
for mỗi bank_tx trong bank:
    tìm trong system có cùng mã; không thấy -> thêm mã vào only_bank
sắp xếp ba list theo mã
```

### Giải pháp 2: sắp xếp theo mã rồi duyệt song song hai sổ

Ý tưởng: sắp xếp bản sao của hai sổ theo mã, rồi đặt một con trỏ `i` ở sổ hệ thống và một con trỏ `j` ở sổ ngân hàng, so hai mã đang trỏ tới và chỉ đi tiếp về phía trước. Vì hai sổ đã xếp tăng dần nên không cần quay lại tìm.

Trên dữ liệu mẫu sau khi sắp xếp:

| Bước | Hệ thống (i) | Ngân hàng (j) | Việc làm |
|---|---|---|---|
| 1 | VP1001 | VP1001 | Cùng mã, tiền bằng nhau, i và j tiến |
| 2 | VP1002 | VP1002 | Cùng mã, tiền bằng nhau, i và j tiến |
| 3 | VP1003 | VP1003 | Cùng mã, tiền khác nhau nên ghi lệch, i và j tiến |
| 4 | VP1005 | VP1004 | VP1004 nhỏ hơn nên chỉ có ở ngân hàng, j tiến |
| 5 | VP1005 | VP1006 | VP1005 nhỏ hơn nên chỉ có ở hệ thống, i tiến |
| 6 | VP1006 | VP1006 | Cùng mã, tiền bằng nhau, xong |

```
sorted_system = bản sao system xếp theo mã
sorted_bank = bản sao bank xếp theo mã
i = 0, j = 0
while i, j còn trong sổ:
    mã bằng nhau -> so tiền (khác thì ghi lệch), i += 1, j += 1
    mã hệ thống nhỏ hơn -> ghi only_system, i += 1
    ngược lại -> ghi only_bank, j += 1
phần còn thừa của sổ nào thì ghi hết vào nhóm "chỉ có ở" của sổ đó
```

Ba list tạo ra đã tăng dần theo mã nên không phải sắp xếp lại. Hai sổ gốc không bị đổi vì chỉ sắp xếp bản sao.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n²) với hai sổ cỡ n: mỗi giao dịch quét cả sổ bên kia. Đo được 17,3 ms (n = 1.000), 253,4 ms (n = 4.000). Gấp đôi n thì chậm khoảng 4 lần | O(n log n) do bước sắp xếp; phần duyệt song song chỉ O(n). Đo được 0,30 ms (n = 1.000), 1,07 ms (n = 4.000). Với 100.000 giao dịch mất khoảng 80 ms |
| Bộ nhớ phụ | O(1) ngoài các list kết quả | O(n) vì tạo hai bản sao đã sắp xếp |
| Độ dễ đọc | Rất dễ: đúng như cách người làm tay, tìm từng mã | Khó hơn: phải hiểu vì sao sắp xếp rồi hai con trỏ chỉ đi tiến là đủ |
| Dễ bảo trì | Dễ sửa vì logic đơn giản, ít chỗ sai | Phải cẩn thận các vòng `while` và phần còn thừa; sai một dòng tăng con trỏ dễ lặp vô hạn hoặc bỏ sót |
| Phù hợp ngày sale | Không: với 100.000 giao dịch cần khoảng 10 tỉ lần so sánh, quá giờ chốt sổ | Có: xử lý 100.000 giao dịch trong chưa đến 1 giây |

Phiên bản Python, máy đo: Python 3.12.3, máy ảo Linux (container), mỗi mốc đo 5 lần rồi lấy trung bình.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 17,3 | 0,30 |
| 2.000 | 66,9 (x3,9) | 0,65 (x2,2) |
| 4.000 | 253,4 (x3,8) | 1,07 (x1,6) |

Nhận xét: giải pháp 1 tăng khoảng 4 lần mỗi khi n gấp đôi, đúng với O(n²). Giải pháp 2 tăng khoảng 2 lần hoặc ít hơn, gần với O(n log n); với n nhỏ thời gian rất bé nên số đo dao động, mỗi lần chạy có thể lệch.

Lựa chọn và lý do: chọn **giải pháp 2** cho ngày sale. Với hơn 100.000 giao dịch, giải pháp 1 cần cỡ 10 tỉ lần so sánh nên không kịp giờ chốt sổ, còn giải pháp 2 chỉ mất chưa đến một giây. Cái giá phải trả là code khó đọc hơn và tốn thêm bộ nhớ cho hai bản sao, nhưng điều này chấp nhận được. Giải pháp 1 vẫn hữu ích để kiểm tra chéo kết quả khi sổ nhỏ (đúng như `kiem_tra.py` đang làm).
