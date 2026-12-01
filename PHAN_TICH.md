# Phân tích lỗi: số dư tiết kiệm online

## 1. Chạy tay balance_after(10000000, 6, 3)

Với tiền gốc 10.000.000đ, lãi suất 6%/năm và thời gian 3 năm, mã nguồn ban đầu tính lãi trên tiền gốc ban đầu ở mọi năm.

| Tầng (years) | Giá trị trả về | Lãi được tính trên |
|---|---:|---:|
| 1 | 10.600.000đ | 10.000.000đ |
| 2 | 11.200.000đ | 10.000.000đ |
| 3 | 11.800.000đ | 10.000.000đ |

**Vì sao năm 1 vẫn đúng:**

Năm 1, số dư đầu năm chính là tiền gốc ban đầu 10.000.000đ. Vì vậy, tính lãi trên `principal` vẫn cho kết quả chính xác là 10.600.000đ.

Từ năm 2 trở đi, lãi phải được tính trên số dư đã bao gồm lãi của năm trước. Mã nguồn cũ vẫn tính trên tiền gốc ban đầu nên không thực hiện đúng lãi kép.

## 2. Phần ghép đúng

Cần lấy số dư cuối năm trước bằng lời gọi đệ quy, sau đó tính lãi trên số dư đó và cộng vào số dư.

```python
previous_balance = balance_after(principal, rate, years - 1)
interest = previous_balance * rate // 100
return previous_balance + interest
```

Kết quả sau khi sửa:

- Năm 1: 10.000.000 + 600.000 = 10.600.000đ.
- Năm 2: 10.600.000 + 636.000 = 11.236.000đ.
- Năm 3: 11.236.000 + 674.160 = 11.910.160đ.

## 3. years = 0 và cơ sở đúng

Trong mã nguồn ban đầu, điều kiện cơ sở chỉ kiểm tra `years == 1`.

Khi gọi:

```python
balance_after(10000000, 6, 0)
```

Điều kiện `years == 1` không đúng nên hàm tiếp tục gọi:

```python
balance_after(10000000, 6, -1)
```

Sau đó `years` tiếp tục giảm xuống -2, -3,... và không bao giờ bằng 1. Điều này khiến chương trình gọi đệ quy liên tục và phát sinh `RecursionError`.

Cần sửa trường hợp cơ sở thành:

```python
if years == 0:
    return principal
```

Vì sau 0 năm, người dùng chưa được hưởng lãi nên số dư vẫn bằng số tiền gửi ban đầu.

## 4. Chạy tay history(10000000, 6, 2)

Các lời gọi diễn ra theo thứ tự:

1. Tầng `years = 2` gọi `history(..., 1)`.
2. Tầng `years = 1` gọi `history(..., 0)`.
3. Tầng `years = 0` trả về `[10000000]`.
4. Tầng `years = 1` thực hiện `.append(10600000)`. List được thêm phần tử nhưng `.append()` trả về `None`. Vì vậy tầng này trả về `None`.
5. Tầng `years = 2` nhận kết quả `None` và tiếp tục gọi `.append()`, dẫn đến lỗi `AttributeError`.

**Tầng trả về None:** Tầng `years = 1`, vì `list.append()` chỉ sửa list tại chỗ và không trả về list.

**Tầng gây AttributeError:** Tầng `years = 2`, vì cố gọi `.append()` trên giá trị `None`.

## 5. history sau khi sửa; số lời gọi

Cách sửa là nhận danh sách từ lời gọi đệ quy, lấy số dư cuối năm trước, tính số dư năm hiện tại, thêm vào danh sách rồi trả về danh sách.

```python
def history(principal, rate, years):
    if years == 0:
        return [principal]

    balances = history(principal, rate, years - 1)
    previous_balance = balances[-1]
    interest = previous_balance * rate // 100
    current_balance = previous_balance + interest

    balances.append(current_balance)

    return balances
```

Hàm `history()` sau khi sửa không gọi lại `balance_after()` ở mỗi tầng. Nó sử dụng phần tử cuối của danh sách để tính số dư năm tiếp theo.

Với `years = n`:

- Tổng số lần gọi `history()` là n + 1 lần, tính cả trường hợp cơ sở.
- Số lần tính lãi là n lần.
- Số lần gọi `balance_after()` là 0 lần.

Nếu gọi `balance_after()` ở mỗi tầng để tính lại số dư thì tổng số lần gọi hàm sẽ là:

n(n + 1) / 2, tức O(n²) lần gọi.

Cách lấy số dư từ phần tử cuối của danh sách giúp tránh việc tính toán lặp lại.

## 6. Làm tròn từng năm và làm tròn ở cuối

Theo quy định của ngân hàng, tiền lãi phải được làm tròn xuống tới đồng ngay trong từng năm trước khi cộng vào số dư.

Ví dụ: Gửi 1đ, lãi suất 50%/năm, kỳ hạn 2 năm.

**Làm tròn từng năm:**

- Năm 1: 1 × 50 // 100 = 0đ tiền lãi, số dư = 1đ.
- Năm 2: 1 × 50 // 100 = 0đ tiền lãi, số dư = 1đ.

Kết quả cuối cùng: 1đ.

**Chỉ làm tròn ở cuối:**

- Sau năm 1: 1 × 1,5 = 1,5đ.
- Sau năm 2: 1,5 × 1,5 = 2,25đ.
- Làm tròn xuống ở cuối: 2đ.

| Số tiền | Lãi suất | Số năm | Làm tròn từng năm | Làm tròn ở cuối |
|---:|---:|---:|---:|---:|
| 1đ | 50% | 2 | 1đ | 2đ |

Hai cách cho kết quả khác nhau nên phải làm tròn xuống ngay trong từng năm bằng phép chia nguyên `//`, đúng theo quy định của ngân hàng.

**Kết luận:**

Mã nguồn ban đầu có ba lỗi chính: tính lãi trên tiền gốc thay vì số dư năm trước, thiếu trường hợp cơ sở `years = 0` và sử dụng `return list.append()` khiến hàm trả về `None`.

Sau khi sửa, hai hàm vẫn sử dụng đệ quy, tính lãi kép chính xác, xử lý được trường hợp rút tiền sau 0 năm và trả về lịch sử số dư đúng.