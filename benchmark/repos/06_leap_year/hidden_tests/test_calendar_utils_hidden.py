from calendar_utils import days_in_month


def test_year_2000_is_leap():
    assert days_in_month(2000, 2) == 29


def test_year_2100_is_not_leap():
    assert days_in_month(2100, 2) == 28


def test_other_months():
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 12) == 31
