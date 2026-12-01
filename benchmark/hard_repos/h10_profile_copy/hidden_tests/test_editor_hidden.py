from editor import with_favorite


def test_favorites_of_the_original_are_unchanged():
    original = {"name": "asha", "prefs": {"theme": "light", "favorites": ["x"]}}
    updated = with_favorite(original, "y")
    assert updated["prefs"]["favorites"] == ["x", "y"]
    assert original["prefs"]["favorites"] == ["x"]
