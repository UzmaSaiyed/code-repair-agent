from items import new_item


def build_catalog(names: list[str]) -> list[dict]:
    return [new_item(name) for name in names]
