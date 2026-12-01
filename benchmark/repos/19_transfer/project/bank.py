from account import Account


def transfer(source: Account, target: Account, amount: float) -> None:
    source.withdraw(amount)
    source.deposit(amount)
