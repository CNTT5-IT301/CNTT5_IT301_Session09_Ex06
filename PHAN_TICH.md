# Phân tích lỗi `PackingQueue` (`hang_dong_goi.py`)

## 1. Chuỗi nút sau 3 lần `enqueue` ở mã hiện tại và nguyên nhân mất `TK102`

Trong mã cũ, nhánh `else` của `enqueue` chỉ gán `self.tail.next = node` mà **quên cập nhật `self.tail = node`**:

- Sau `enqueue("TK101")` (hàng rỗng):
  ```text
  head, tail -> [TK101 | next=None]      (_size = 1)
  ```
- Sau `enqueue("TK102")`:
  ```text
  head, tail -> [TK101 | next] -> [TK102 | next=None]      (_size = 2)
  ```
- Sau `enqueue("TK103")`: vì `tail` vẫn đang trỏ vào `TK101`, lệnh `self.tail.next = node` **ghi đè** `TK101.next` sang `TK103`:
  ```text
  head, tail -> [TK101 | next] -> [TK103 | next=None]      (_size = 3)

  [TK102 | next=None]  (mất liên kết, không còn con trỏ nào trỏ tới)
  ```

- **Vị trí các nút/con trỏ:** cả `head` và `tail` đều trỏ tới `TK101`; `TK101.next` trỏ tới `TK103`; nút `TK102` bị tách khỏi chuỗi (mồ côi).
- **Vì sao `TK102` bị mất và báo `IndexError` ở lần `dequeue` thứ 3:** do `tail` không dịch chuyển sang nút mới, mỗi lần `enqueue` từ phần tử thứ 3 trở đi đều ghi đè `TK101.next`, làm đứt liên kết tới nút trước đó (`TK102`). Chuỗi thực tế chỉ còn 2 nút (`TK101 -> TK103`), nhưng `_size` vẫn tăng thành 3, nên lần `dequeue` thứ 3 gặp `head is None` và ném `IndexError("hàng đợi rỗng")`.

---

## 2. Sửa `enqueue` và vì sao `peek()` trả sai đơn sau khi sửa

- **Sửa `enqueue`:** thêm `self.tail = node` trong nhánh `else` để `tail` luôn trỏ tới nút mới nhất ở cuối hàng.
- **Vì sao `peek()` trả sai sau khi sửa `enqueue`:** mã cũ viết `return self.tail.value`. Trước khi sửa `enqueue`, lỗi `tail` đứng yên tại `TK101` vô tình che giấu lỗi của `peek()`. Sau khi sửa `enqueue`, `tail` di chuyển đúng về cuối hàng (`TK103`), nên `peek()` lại trả về đơn mới vào sau cùng (`TK103`) thay vì đơn đứng đầu hàng (`TK101`).
- **Sửa `peek`:** đổi `return self.tail.value` thành `return self.head.value`.

---

## 3. Chạy tay kịch bản "hàng rỗng rồi thêm 2 đơn" (khi chưa sửa `dequeue`)

Sau khi sửa `enqueue` và `peek`, chạy tiếp 3 lần `dequeue()` rồi thêm `TK104`, `TK105`:

- Sau lần `dequeue()` thứ 3 (lấy `TK103`):
  - `self.head = self.head.next` -> `head` thành `None`.
  - `_size` thành `0`.
  - Nhưng `tail` **không được đặt lại**, vẫn trỏ tới nút cũ `[TK103 | next=None]`.
- Khi gọi `enqueue("TK104")`:
  - Điều kiện `if self.tail is None:` là **sai** (vì `tail` vẫn là nút `TK103`).
  - Mã đi vào nhánh `else`, gắn nút `TK104` vào sau nút `TK103` đã bị lấy ra (`TK103.next = TK104`), rồi chuyển `tail` sang `TK104`.
  - Trong khi đó `head` **vẫn là `None`**, nên hàng coi như rỗng khi gọi `dequeue()`/`peek()` -> ném `IndexError("hàng đợi rỗng")` dù `TK104` và `TK105` đã được thêm.

---

## 4. Sửa `dequeue` và lý do `enqueue` kiểm tra `tail is None`

- **Sửa `dequeue`:** sau khi cập nhật `self.head = self.head.next`, nếu `self.head is None` thì đặt `self.tail = None`:
  ```python
  if self.head is None:
      self.tail = None
  ```
- **Vì sao `enqueue` dựa vào `self.tail is None` để nhận biết hàng rỗng:**
  - Hàng đợi giữ bất biến (invariant): hàng rỗng $\iff$ `head is None` $\iff$ `tail is None` $\iff$ `_size == 0`.
  - Ở nhánh không rỗng, `enqueue` trực tiếp truy cập `self.tail.next = node`. Kiểm tra `self.tail is None` vừa xác định trường hợp hàng rỗng (cần gán cả `head` lẫn `tail`), vừa đảm bảo `self.tail` chắc chắn khác `None` trước khi truy cập `.next` (tránh `AttributeError`).

---

## 5. Độ phức tạp Big-O

| Thao tác | Độ phức tạp | Giải thích |
| --- | --- | --- |
| `enqueue(order)` | `O(1)` | Gắn trực tiếp sau `tail` và cập nhật `tail`. |
| `dequeue()` | `O(1)` | Lấy giá trị ở `head` và dịch `head = head.next`. |
| `peek()` | `O(1)` | Đọc trực tiếp `head.value`. |
| `size()` | `O(1)` | Trả về biến đếm `_size` được duy trì sẵn. |

- **Nếu không có `tail`:** `enqueue` phải duyệt từ `head` đến nút cuối cùng (`cur.next is None`) rồi mới gắn nút mới, tốn `O(n)` với `n` là số đơn hiện có trong hàng.

---

## 6. Bốn bộ dữ liệu thử và kết quả mong đợi

1. **Hàng 1 đơn**
   - Thao tác: `enqueue("TK201")` -> `size()`, `peek()`, `dequeue()`, `size()`.
   - Kết quả mong đợi: `size() == 1`, `peek() == "TK201"`, `dequeue() == "TK201"`, sau đó `size() == 0`, `head is None`, `tail is None`.

2. **Lấy hết rồi thêm lại**
   - Thao tác: `enqueue("TK101")`, `enqueue("TK102")`, `dequeue()`, `dequeue()` (kiểm tra rỗng), sau đó `enqueue("TK103")`, `enqueue("TK104")`, `peek()`, `dequeue()`, `dequeue()`, `size()`.
   - Kết quả mong đợi: hai lần lấy đầu trả `"TK101"`, `"TK102"` với `head is None` và `tail is None`; sau khi thêm lại, `peek() == "TK103"`, hai lần lấy tiếp trả `"TK103"`, `"TK104"`, cuối cùng `size() == 0`.

3. **Peek (và dequeue) khi rỗng**
   - Thao tác: trên hàng mới tạo (hoặc vừa lấy hết), gọi `peek()` và `dequeue()`.
   - Kết quả mong đợi: đều ném `IndexError("hàng đợi rỗng")`.

4. **Thêm xen kẽ lấy**
   - Thao tác: `enqueue("TK301")`, `enqueue("TK302")`, `dequeue()`, `enqueue("TK303")`, `peek()`, `dequeue()`, `enqueue("TK304")`, `dequeue()`, `dequeue()`, `size()`.
   - Kết quả mong đợi: lần lượt lấy ra `"TK301"`, `peek() == "TK302"`, lấy tiếp `"TK302"`, `"TK303"`, `"TK304"`, cuối cùng `size() == 0`, `head is None`, `tail is None`.

---

## 7. Vì sao test kiểm tra `q.tail is None` ngay sau khi lấy hết?

- Khi quên đặt `self.tail = None`, kết quả trả về của chính các lệnh `dequeue()` và `size() == 0` tại thời điểm đó **vẫn đúng**, nên lỗi bị ẩn đi và chỉ bộc lộ muộn hơn khi có đơn mới `enqueue` vào.
- Kiểm tra `q.tail is None` bắt trực tiếp việc vi phạm bất biến trạng thái (`head is None` phải đi kèm `tail is None`) ngay tại nguồn gốc lỗi.
- Ngoài ra, giữ `tail` trỏ vào nút cuối đã bị lấy ra còn gây giữ tham chiếu thừa (nút cũ không được bộ thu gom rác giải phóng).
