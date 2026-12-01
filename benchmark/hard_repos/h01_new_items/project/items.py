def new_item(name: str, tags: list = []) -> dict:
    tags.append("new")
    return {"name": name, "tags": tags}
