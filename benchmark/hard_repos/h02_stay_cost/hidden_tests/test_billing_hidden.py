from billing import stay_total


def test_stay_across_a_month_end():
    assert stay_total("2026-02-27", "2026-03-01", 80, 50) == 210


def test_one_night_with_fee():
    assert stay_total("2026-05-10", "2026-05-11", 90, 30) == 120


def test_long_stay():
    assert stay_total("2026-06-01", "2026-06-11", 10, 5) == 105
