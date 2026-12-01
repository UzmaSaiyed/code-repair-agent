from editor import with_theme


def test_new_profile_has_the_new_theme():
    original = {"name": "asha", "prefs": {"theme": "light", "favorites": []}}
    assert with_theme(original, "dark")["prefs"]["theme"] == "dark"


def test_original_profile_is_unchanged():
    original = {"name": "asha", "prefs": {"theme": "light", "favorites": []}}
    with_theme(original, "dark")
    assert original["prefs"]["theme"] == "light"
