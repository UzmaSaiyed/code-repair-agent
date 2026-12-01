from catalog import build_catalog


def test_one_item():
    assert build_catalog(["pen"])[0]["tags"] == ["new"]


def test_each_item_has_one_new_tag():
    catalog = build_catalog(["ink", "paper"])
    assert [item["tags"] for item in catalog] == [["new"], ["new"]]
