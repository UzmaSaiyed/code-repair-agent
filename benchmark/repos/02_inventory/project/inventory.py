def items_to_reorder(stock: dict[str, int], minimum: int) -> list[str]:
    """Return the names of items with less than the minimum quantity, sorted."""
    return sorted(name for name, quantity in stock.items() if quantity <= minimum)