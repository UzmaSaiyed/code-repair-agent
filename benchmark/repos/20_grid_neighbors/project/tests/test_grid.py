from grid import neighbors


def test_top_left_corner():
    assert neighbors(0, 0, 3, 3) == [(0, 1), (1, 0)]


def test_bottom_right_corner():
    assert neighbors(2, 2, 3, 3) == [(1, 2), (2, 1)]
