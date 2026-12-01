from app import is_debug, retry_count


def test_false_is_kept():
    assert is_debug({"debug": False}) is False


def test_default_debug_when_missing():
    assert is_debug({}) is True


def test_normal_value():
    assert retry_count({"retries": 5}) == 5
