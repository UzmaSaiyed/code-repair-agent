from scheduler import can_book, first_free_slot


def test_long_meeting_hides_a_short_one():
    assert first_free_slot([(9, 17), (10, 11)], 1) is None


def test_unsorted_meetings():
    assert first_free_slot([(11, 12), (9, 10)], 1) == 10


def test_before_the_first_meeting():
    assert first_free_slot([(12, 13)], 2) == 9


def test_back_to_back_on_the_other_side():
    assert can_book([(10, 11)], (9, 10))
