USERS = {1: {"name": "Asha"}, 2: {"name": "Ravi"}, 3: {"name": "Meera"}}


def load_user(user_id: int) -> dict:
    return dict(USERS[user_id])


def save_user(user_id: int, data: dict) -> None:
    USERS[user_id] = dict(data)
