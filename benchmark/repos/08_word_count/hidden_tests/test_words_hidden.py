from words import word_count


def test_all_caps_and_mixed_case():
    assert word_count("Apple apple APPLE") == {"apple": 3}


def test_punctuation_and_case():
    assert word_count("Hello, hello!") == {"hello": 2}
