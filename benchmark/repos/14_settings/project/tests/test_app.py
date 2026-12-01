from app import retry_count


def test_default_when_missing():
    assert retry_count({}) == 3


def test_zero_is_kept():
    assert retry_count({"retries": 0}) == 0
