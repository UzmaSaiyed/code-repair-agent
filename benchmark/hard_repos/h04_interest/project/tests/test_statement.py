from statement import projected_balance


def test_one_year():
    assert projected_balance(1000, 10, 1) == 1100.0


def test_two_years():
    assert projected_balance(1000, 10, 2) == 1210.0
