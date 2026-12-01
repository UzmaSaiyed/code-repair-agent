from accounts import clone_profile


def with_theme(profile: dict, theme: str) -> dict:
    updated = clone_profile(profile)
    updated["prefs"]["theme"] = theme
    return updated


def with_favorite(profile: dict, name: str) -> dict:
    updated = clone_profile(profile)
    updated["prefs"]["favorites"].append(name)
    return updated
