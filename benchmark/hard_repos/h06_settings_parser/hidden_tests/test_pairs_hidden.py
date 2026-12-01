from pairs import parse_pairs


def test_empty_value():
    assert parse_pairs("k=;z=1") == {"k": "", "z": "1"}


def test_trailing_separator_and_spaces():
    assert parse_pairs(" a = 1 ; b = x=y ;") == {"a": "1", "b": "x=y"}
