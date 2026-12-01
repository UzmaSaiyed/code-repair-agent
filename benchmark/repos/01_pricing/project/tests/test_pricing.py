from pricing import apply_discount


def test_ten_percent_discount():
    assert apply_discount(200.0, 10) == 180.0


def test_zero_discount_keeps_price():
    assert apply_discount(99.5, 0) == 99.5