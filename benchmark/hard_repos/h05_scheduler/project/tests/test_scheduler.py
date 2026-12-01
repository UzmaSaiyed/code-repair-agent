from scheduler import can_book, first_free_slot


def test_back_to_back_is_allowed():
    assert can_book([(9, 10)], (10, 11))


def test_real_overlap_is_refused():
    assert not can_book([(9, 11)], (10, 12))


def test_free_slot_between_meetings():
    assert first_free_slot([(9, 10), (12, 13)], 2) == 10
