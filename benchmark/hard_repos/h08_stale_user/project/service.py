from store import load_user, save_user

_cache = {}


def get_user(user_id: int) -> dict:
    if user_id not in _cache:
        _cache[user_id] = load_user(user_id)
    return _cache[user_id]


def rename_user(user_id: int, name: str) -> None:
    user = dict(load_user(user_id))
    user["name"] = name
    save_user(user_id, user)
