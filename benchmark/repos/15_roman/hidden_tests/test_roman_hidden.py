from roman import to_roman


def test_nine_hundred():
    assert to_roman(900) == "CM"


def test_year_1900():
    assert to_roman(1900) == "MCM"


def test_year_944():
    assert to_roman(944) == "CMXLIV"
