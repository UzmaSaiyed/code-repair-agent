from words import word_count


def test_counts_repeated_words():
    assert word_count("the cat the dog")["the"] == 2


def test_ignores_case():
    assert word_count("the cat The dog")["the"] == 2
