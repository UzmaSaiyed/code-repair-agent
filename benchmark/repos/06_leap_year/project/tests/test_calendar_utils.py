from calendar_utils import days_in_month


def test_leap_year_february():
    assert days_in_month(2024, 2) == 29


def test_century_year_is_not_leap():
    assert days_in_month(1900, 2) == 28
