from billing import stay_total


def test_no_cleaning_fee():
    assert stay_total("2026-03-01", "2026-03-04", 100) == 300


def test_cleaning_fee_is_charged_once():
    assert stay_total("2026-03-01", "2026-03-04", 100, 20) == 320
