from grid import neighbors


def test_middle_cell():
    assert neighbors(1, 1, 3, 3) == [(0, 1), (1, 0), (1, 2), (2, 1)]


def test_single_cell_grid():
    assert neighbors(0, 0, 1, 1) == []


def test_right_edge_of_wide_grid():
    assert neighbors(0, 3, 2, 4) == [(0, 2), (1, 3)]
