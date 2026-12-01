def apply_discount(price: float, percent: float) -> float:
    return round(price - price * percent / 10, 2)