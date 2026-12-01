from pager import paginate


def test_last_page_is_partial():
    assert paginate(list(range(10)), 4, 3) == [9]


def test_page_past_the_end_is_empty():
    assert paginate(list(range(10)), 5, 3) == []


def test_page_bigger_than_list():
    assert paginate([1, 2], 1, 10) == [1, 2]
