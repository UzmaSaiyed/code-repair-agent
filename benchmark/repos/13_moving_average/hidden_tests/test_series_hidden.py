from series import moving_average


def test_window_equal_to_length():
    assert moving_average([1, 2, 3], 3) == [2.0]


def test_window_bigger_than_list():
    assert moving_average([1, 2], 5) == []


def test_window_of_one():
    assert moving_average([5, 6], 1) == [5.0, 6.0]
