from stay import nights


def stay_total(check_in: str, check_out: str, nightly_rate: float, cleaning_fee: float = 0) -> float:
    return nights(check_in, check_out) * (nightly_rate + cleaning_fee)
