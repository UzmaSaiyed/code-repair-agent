from convert import f_to_c


def test_freezing_point():
    assert f_to_c(32) == 0.0


def test_same_value_at_minus_forty():
    assert f_to_c(-40) == -40.0


def test_body_temperature():
    assert f_to_c(98.6) == 37.0
