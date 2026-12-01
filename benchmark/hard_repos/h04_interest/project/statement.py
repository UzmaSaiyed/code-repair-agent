from interest import compound


def projected_balance(balance: float, rate_percent: float, years: int) -> float:
    return round(compound(balance, rate_percent, years), 2)
