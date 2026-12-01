from prices import PRICES


class Cart:
    def __init__(self):
        self.lines = {}

    def add(self, item: str, quantity: int = 1) -> None:
        self.lines[item] = self.lines.get(item, 0) + quantity

    def total(self) -> float:
        return sum(PRICES[item] for item in self.lines)
