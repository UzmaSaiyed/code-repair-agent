def c_to_f(celsius: float) -> float:
    return round(celsius * 9 / 5 + 32, 2)


def f_to_c(fahrenheit: float) -> float:
    return round((fahrenheit - 32) * 9 / 5, 2)
