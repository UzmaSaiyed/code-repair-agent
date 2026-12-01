from slug import slugify


def test_dash_between_words():
    assert slugify("a - b") == "a-b"


def test_leading_dash_is_removed():
    assert slugify("- start") == "start"


def test_symbols_inside_a_word():
    assert slugify("C++ tips") == "c-tips"
