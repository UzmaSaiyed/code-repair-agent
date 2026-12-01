from service import get_user, rename_user
from store import load_user


def test_rename_twice():
    assert get_user(2)["name"] == "Ravi"
    rename_user(2, "Rahul")
    rename_user(2, "Rohan")
    assert get_user(2)["name"] == "Rohan"
    assert load_user(2)["name"] == "Rohan"


def test_rename_without_reading_first():
    rename_user(3, "Maya")
    assert get_user(3)["name"] == "Maya"
