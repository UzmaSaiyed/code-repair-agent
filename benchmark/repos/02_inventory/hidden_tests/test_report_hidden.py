from report import reorder_report


def test_item_at_the_minimum_is_not_reordered():
    assert reorder_report({"mugs": 5}, 5) == "Nothing to reorder"


def test_empty_item_is_reordered():
    assert reorder_report({"x": 0, "y": 1}, 1) == "Reorder: x"


def test_names_are_sorted():
    assert reorder_report({"b": 1, "a": 1}, 2) == "Reorder: a, b"