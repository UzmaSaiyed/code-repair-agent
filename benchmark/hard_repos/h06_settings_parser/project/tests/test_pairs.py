from pairs import parse_pairs


def test_simple_pairs():
    assert parse_pairs("a=1;b=2") == {"a": "1", "b": "2"}


def test_value_with_equals_sign():
    assert parse_pairs("url=http://x.com?q=1") == {"url": "http://x.com?q=1"}
