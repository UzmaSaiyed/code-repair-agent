from items import new_item


def test_given_tags_are_kept():
    assert new_item("mug", ["sale"])["tags"] == ["sale", "new"]


def test_given_list_is_not_changed():
    tags = ["sale"]
    new_item("mug", tags)
    assert tags == ["sale"]


def test_calls_do_not_share_tags():
    first = new_item("a")
    second = new_item("b")
    assert first["tags"] == ["new"] and second["tags"] == ["new"]
