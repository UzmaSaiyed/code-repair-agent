from service import get_user, rename_user


def test_rename_is_visible():
    assert get_user(1)["name"] == "Asha"
    rename_user(1, "Asia")
    assert get_user(1)["name"] == "Asia"
