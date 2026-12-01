from inventory import items_to_reorder


def reorder_report(stock: dict[str, int], minimum: int) -> str:
    names = items_to_reorder(stock, minimum)
    if not names:
        return "Nothing to reorder"
    return "Reorder: " + ", ".join(names)