from statement import projected_balance


def test_three_years():
    assert projected_balance(1000, 10, 3) == 1331.0


def test_zero_years():
    assert projected_balance(100, 5, 0) == 100.0


def test_zero_rate():
    assert projected_balance(200, 0, 5) == 200.0
