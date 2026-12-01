from pricing import apply_discount


def test_fifty_percent():
    assert apply_discount(80.0, 50) == 40.0


def test_rounding():
    assert apply_discount(19.99, 15) == 16.99