from bill import split_cents


def test_even_split():
    assert split_cents(90, 3) == [30, 30, 30]


def test_extra_cent_goes_to_the_first_people():
    assert split_cents(100, 3) == [34, 33, 33]
