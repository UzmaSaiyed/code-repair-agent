from wrapper import wrap


def test_space_counts_towards_the_width():
    assert wrap("aaaa bbbb cc", 8) == ["aaaa", "bbbb cc"]


def test_short_text_stays_on_one_line():
    assert wrap("hi there", 20) == ["hi there"]
