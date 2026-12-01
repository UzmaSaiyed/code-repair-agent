from roman import to_roman


def test_small_number():
    assert to_roman(4) == "IV"


def test_year_1994():
    assert to_roman(1994) == "MCMXCIV"
