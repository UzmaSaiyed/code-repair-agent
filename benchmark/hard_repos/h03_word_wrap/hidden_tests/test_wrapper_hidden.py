from wrapper import wrap


def test_word_longer_than_the_width():
    assert wrap("extraordinary day", 5) == ["extraordinary", "day"]


def test_empty_text():
    assert wrap("", 5) == []


def test_exact_fit():
    assert wrap("ab cd ef", 5) == ["ab cd", "ef"]
