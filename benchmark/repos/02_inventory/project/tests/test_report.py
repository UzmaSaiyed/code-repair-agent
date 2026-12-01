from report import reorder_report


def test_lists_items_below_minimum():
    stock = {"pens": 3, "ink": 10, "paper": 5}
    assert reorder_report(stock, 5) == "Reorder: pens"


def test_nothing_to_reorder():
    assert reorder_report({"pens": 9}, 5) == "Nothing to reorder"