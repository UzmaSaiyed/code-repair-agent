from text import title_case


def test_plain_words():
    assert title_case("hello world") == "Hello World"


def test_apostrophe():
    assert title_case("don't stop") == "Don't Stop"
