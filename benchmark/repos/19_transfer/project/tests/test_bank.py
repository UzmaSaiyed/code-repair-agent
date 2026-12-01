from account import Account
from bank import transfer


def test_money_moves():
    source, target = Account(100), Account(50)
    transfer(source, target, 30)
    assert source.balance == 70
    assert target.balance == 80


def test_deposit_and_withdraw():
    account = Account(10)
    account.deposit(5)
    account.withdraw(3)
    assert account.balance == 12
