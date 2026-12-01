def compound(balance: float, rate_percent: float, years: int) -> float:
    principal = balance
    for _ in range(years):
        balance += principal * rate_percent / 100
    return balance
