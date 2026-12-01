from convert import c_to_f, f_to_c


def test_boiling_point():
    assert f_to_c(212) == 100.0


def test_celsius_to_fahrenheit():
    assert c_to_f(100) == 212.0
