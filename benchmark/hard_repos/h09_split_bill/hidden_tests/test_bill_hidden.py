from bill import split_cents


def test_five_cents_two_people():
    assert split_cents(5, 2) == [3, 2]


def test_fewer_cents_than_people():
    assert split_cents(1, 3) == [1, 0, 0]


def test_total_is_always_kept():
    for total in range(0, 60):
        for people in range(1, 8):
            assert sum(split_cents(total, people)) == total
