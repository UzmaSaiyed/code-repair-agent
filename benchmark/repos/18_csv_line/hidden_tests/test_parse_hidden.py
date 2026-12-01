from parse import parse_line


def test_quoted_first_field():
    assert parse_line('"x,y",z') == ["x,y", "z"]


def test_empty_field():
    assert parse_line("a,,b") == ["a", "", "b"]


def test_spaces_are_removed():
    assert parse_line("a , b ,c") == ["a", "b", "c"]
