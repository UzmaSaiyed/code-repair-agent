from slug import slugify


def test_simple_title():
    assert slugify("Hello World") == "hello-world"


def test_symbol_between_words():
    assert slugify("Rock & Roll") == "rock-roll"
