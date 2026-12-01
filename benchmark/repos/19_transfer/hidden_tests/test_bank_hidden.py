import pytest

from account import Account
from bank import transfer


def test_whole_balance_can_move():
    source, target = Account(40), Account(0)
    transfer(source, target, 40)
    assert (source.balance, target.balance) == (0, 40)


def test_not_enough_money_changes_nothing():
    source, target = Account(10), Account(10)
    with pytest.raises(ValueError):
        transfer(source, target, 25)
    assert (source.balance, target.balance) == (10, 10)
