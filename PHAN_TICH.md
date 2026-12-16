# Phân tích và thiết kế: máy tính công thức giá

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `tokenize(expr)` | Chuỗi công thức `str` | Danh sách token: số nguyên `int`, toán tử và ngoặc dạng `str` | Ký tự ngoài `0-9`, `+ - * / ( )` và khoảng trắng: `ValueError("Ký tự không hợp lệ: x")`. Chuỗi rỗng trả `[]`; bước chuyển hậu tố sẽ báo cú pháp sai. |
| `to_postfix(tokens)` | Danh sách token từ `tokenize` | Danh sách token hậu tố | Ngoặc mở/đóng không ghép cặp: `ValueError("Ngoặc không khớp")`. Rỗng, thiếu số, thừa toán tử, hai số liền nhau, ngoặc rỗng, số âm một ngôi hoặc hai biểu thức cạnh nhau: `ValueError("Biểu thức sai cú pháp")`. |
| `calculate(expr)` | Chuỗi trung tố `str` | Số nguyên sau khi tokenize → chuyển hậu tố → tính hậu tố | Giữ nguyên lỗi `ValueError` do ký tự/cú pháp/ngoặc; phép chia cho 0 phát sinh `ZeroDivisionError("Chia cho 0")`. |
| `price_message(name, expr)` | Tên mặt hàng `str`, công thức `str` | Chuỗi `Giá <name>: <kết quả>đ` | Bắt `ValueError` và `ZeroDivisionError`, trả `Lỗi công thức <name>: <thông báo lỗi>`. |

## 2. Chạy tay chuyển hậu tố

Biểu thức: `(199000 - 20000) * 90 / 100`. Stack hiển thị từ trái sang phải, đỉnh Stack ở bên phải.

| Token | Stack toán tử | Hậu tố đến lúc đó |
|---|---|---|
| `(` | `(` | `[]` |
| `199000` | `(` | `[199000]` |
| `-` | `( -` | `[199000]` |
| `20000` | `( -` | `[199000, 20000]` |
| `)` | `[]` | `[199000, 20000, -]` |
| `*` | `*` | `[199000, 20000, -]` |
| `90` | `*` | `[199000, 20000, -, 90]` |
| `/` | `/` | `[199000, 20000, -, 90, *]` |
| `100` | `/` | `[199000, 20000, -, 90, *, 100]` |
| Kết thúc | `[]` | `[199000, 20000, -, 90, *, 100, /]` |

Kết quả: `(199000 - 20000) * 90 / 100 = 161100`.

## 3. "Lớn hơn" hay "lớn hơn hoặc bằng"

Xét `100000 - 20000 - 10000`.

- Nếu chỉ lấy toán tử trên Stack khi độ ưu tiên **lớn hơn**: toán tử `-` thứ hai không đẩy `-` thứ nhất ra. Hậu tố thành `[100000, 20000, 10000, -, -]`, tương đương `100000 - (20000 - 10000)`, kết quả `90000` — sai quy tắc.
- Nếu lấy khi độ ưu tiên **lớn hơn hoặc bằng**: `-` thứ nhất được đưa ra trước khi đẩy `-` thứ hai. Hậu tố thành `[100000, 20000, -, 10000, -]`, kết quả `(100000 - 20000) - 10000 = 70000` — đúng quy tắc trái sang phải.

Vì vậy điều kiện trong vòng lặp là `OPERATORS[operators[-1]] >= OPERATORS[tok]`. Điều kiện này cũng xử lý đúng `1000 / 10 / 2 = 50`.

## 4. Phát hiện sai cú pháp

Dùng biến trạng thái `expect_operand` để biết vị trí hiện tại đang cần một số/ngoặc mở hay cần toán tử/ngoặc đóng.

| Trạng thái | Token được phép | Token bị từ chối |
|---|---|---|
| Bắt đầu biểu thức hoặc vừa gặp toán tử `+ - * /` hoặc `(` | Số nguyên hoặc `(` | Toán tử, `)`, số thứ hai liên tiếp |
| Vừa đọc số nguyên | Toán tử hoặc `)` | Số nguyên tiếp theo, `(` ngay sau số |
| Vừa đóng `)` | Toán tử hoặc `)` | Số nguyên hoặc `(` ngay sau ngoặc đóng |
| Kết thúc danh sách token | Phải vừa đọc xong một số/biểu thức và không còn ngoặc mở | Kết thúc khi đang chờ toán hạng; còn ngoặc mở |

- `2 3`: sau số `2`, trạng thái yêu cầu toán tử; số `3` không hợp lệ.
- `(2)(3)`: sau `)`, trạng thái yêu cầu toán tử; `(` tiếp theo không hợp lệ.
- `300000 +`, `+ 5`, `2 * * 3`, `-5 + 2`: xuất hiện toán tử ở vị trí cần toán hạng hoặc kết thúc khi còn thiếu toán hạng.
- `()`: gặp `)` khi đang chờ toán hạng, nên là biểu thức sai cú pháp.
- Ngoặc đóng không có ngoặc mở tương ứng hoặc còn ngoặc mở khi kết thúc: báo `Ngoặc không khớp`.
- Tokenizer chỉ chấp nhận chữ số ASCII, bốn toán tử, ngoặc và khoảng trắng. Dấu phẩy, chữ cái, dấu gạch dưới, dấu chấm đều bị từ chối trước khi tính.

## 5. Độ phức tạp

Gọi `n` là độ dài chuỗi công thức (và do đó số token không vượt quá `n`).

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `tokenize` | `O(n)` — mỗi ký tự được đọc một lần | `O(n)` — danh sách token |
| `to_postfix` | `O(n)` — mỗi token được đưa vào/ra Stack tối đa một lần | `O(n)` — Stack toán tử và danh sách hậu tố |
| `calculate` | `O(n)` — gồm tokenize, chuyển hậu tố và tính hậu tố | `O(n)` — các danh sách/Stack trung gian |

Stack toán tử có độ sâu tối đa `O(n)`. Với biểu thức ngoặc lồng nhau sâu `d`, phần Stack do ngoặc đang mở và toán tử chờ trong các tầng đó cần `O(d)`; thuật toán không dùng đệ quy nên không bị giới hạn độ sâu đệ quy Python.

## Nghiên cứu mở rộng

### Vì sao không dùng `eval`

`eval` phân tích và thực thi chuỗi như một biểu thức Python. Tài liệu Python cảnh báo rõ việc gọi `eval` với dữ liệu không đáng tin cậy có thể tạo lỗ hổng bảo mật. Nếu người bán nhập một biểu thức có lời gọi hàm hoặc truy cập đối tượng, chương trình có thể thực thi hành động ngoài phép tính giá. Việc giới hạn `globals`/`locals` không nên được xem là cơ chế sandbox an toàn.

`ast.literal_eval` an toàn hơn cho dữ liệu literal vì chỉ xử lý các cấu trúc literal được cho phép, không thực thi phép toán hay lời gọi hàm tùy ý. Tuy nhiên, nó **không** phải bộ tính biểu thức: `ast.literal_eval("2 * 3")` phát sinh `ValueError`. Do đó nó không đáp ứng yêu cầu công thức số học.

### Bảng thử nghiệm

| Thử | `eval` | `calculate` |
|---|---|---|
| Chuỗi mã `__import__('os').getcwd()` | Thực thi lời gọi hàm và trả về thư mục hiện tại | Từ chối tại ký tự `_`: `ValueError("Ký tự không hợp lệ: _")` |
| `1000 / 3` | `333.3333333333333` (float) | `333` (chia lấy phần nguyên) |
| `ast.literal_eval("2 * 3")` | Không áp dụng | `ast.literal_eval` phát sinh `ValueError`; `calculate("2 * 3")` trả `6` |
| Thời gian công thức 1.000 phép | Đo bằng `timeit` trong `nghien_cuu.py` | Đo bằng `timeit` trong `nghien_cuu.py` |

### Phiên bản Python và máy đo

Chạy `python nghien_cuu.py` để in phiên bản Python, nền tảng, công thức benchmark và thời gian thực tế. Kết quả thời gian phụ thuộc CPU, phiên bản Python và tải hệ thống; không nên ghi một con số cố định thay cho số đo trên máy chạy bài.

### Trả lời nhóm bảo mật

Không nên dùng `eval` chỉ vì nhanh hoặc ngắn mã. Ô giá là dữ liệu do người dùng kiểm soát, còn `eval` biến dữ liệu đó thành mã Python có thể thực thi. Tính năng chỉ cần bốn phép toán và ngoặc nên bộ tokenizer + shunting-yard + evaluator có tập cú pháp cho phép rõ ràng, không có khả năng gọi hàm hay truy cập hệ thống. Đây là giải pháp vừa đáp ứng quy tắc giá nguyên đồng, vừa giảm bề mặt tấn công. Tốc độ cần đo và tối ưu trong phạm vi bộ phân tích cú pháp an toàn, không đánh đổi an toàn bằng thực thi mã tùy ý.

### Nguồn đã đọc

1. Python Software Foundation, *Built-in Functions — `eval`*, https://docs.python.org/3/library/functions.html#eval
2. Python Software Foundation, *`ast.literal_eval`*, https://docs.python.org/3/library/ast.html#ast.literal_eval
3. PortSwigger, *Python code injection*, https://portswigger.net/kb/issues/00100f10_python-code-injection
4. MITRE, *CWE-95: Eval Injection*, https://cwe.mitre.org/data/definitions/95.html
