
"""Tính số dư tiết kiệm online tự tái tục trên ví MoMo."""


def balance_after(principal, rate, years):
    # Sau 0 năm, số dư vẫn bằng tiền gốc ban đầu.
    if years == 0:
        return principal

    # Lấy số dư cuối năm trước.
    previous_balance = balance_after(principal, rate, years - 1)

    # Tính lãi trên số dư năm trước.
    interest = previous_balance * rate // 100

    # Trả về số dư cuối năm hiện tại.
    return previous_balance + interest


def history(principal, rate, years):
    # Năm 0: số dư bằng tiền gốc ban đầu.
    if years == 0:
        return [principal]

    # Lấy lịch sử từ năm 0 đến năm trước.
    balances = history(principal, rate, years - 1)

    # Lấy số dư cuối năm trước.
    previous_balance = balances[-1]

    # Tính số dư cuối năm hiện tại.
    interest = previous_balance * rate // 100
    current_balance = previous_balance + interest

    # Thêm số dư năm hiện tại vào danh sách.
    balances.append(current_balance)

    return balances


if __name__ == "__main__":
    print("Gửi 10.000.000đ, lãi 6%/năm, sau 1 năm:", balance_after(10000000, 6, 1))
    print("Gửi 10.000.000đ, lãi 6%/năm, sau 3 năm:", balance_after(10000000, 6, 3))
    print("Lịch sử 3 năm:", history(10000000, 6, 3))
    print("Rút ngay trong năm đầu (0 năm):", balance_after(10000000, 6, 0))
