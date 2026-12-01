from cart import Cart


def test_quantity_counts():
    cart = Cart()
    cart.add("pen", 2)
    assert cart.total() == 3.0


def test_two_different_items():
    cart = Cart()
    cart.add("pen", 2)
    cart.add("book", 1)
    assert cart.total() == 15.0
