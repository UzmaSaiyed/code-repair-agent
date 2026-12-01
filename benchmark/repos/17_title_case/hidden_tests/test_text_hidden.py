from text import title_case


def test_contraction_in_the_middle():
    assert title_case("it's a trap") == "It's A Trap"


def test_name_with_apostrophe():
    assert title_case("o'neil") == "O'neil"


def test_already_capital_letters():
    assert title_case("hELLO wORLD") == "Hello World"
