from intervals import merge


def test_touching_intervals():
    assert merge([[5, 6], [1, 2], [2, 5]]) == [[1, 6]]


def test_empty_list():
    assert merge([]) == []


def test_contained_interval():
    assert merge([[4, 5], [1, 10]]) == [[1, 10]]
