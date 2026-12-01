from series import moving_average


def test_window_of_two():
    assert moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]


def test_window_of_three():
    assert moving_average([2, 4, 6, 8, 10], 3) == [4.0, 6.0, 8.0]
