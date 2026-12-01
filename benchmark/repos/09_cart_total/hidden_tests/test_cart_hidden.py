from cart import Cart


def test_adding_the_same_item_twice():
    cart = Cart()
    cart.add("bag")
    cart.add("bag", 2)
    assert cart.total() == 60.0


def test_empty_cart():
    assert Cart().total() == 0
