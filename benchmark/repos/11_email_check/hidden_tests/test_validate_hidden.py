from validate import is_valid_email


def test_missing_name():
    assert not is_valid_email("@example.com")


def test_domain_without_dot():
    assert not is_valid_email("a@b")


def test_two_at_signs():
    assert not is_valid_email("a@@b.com")


def test_short_valid_address():
    assert is_valid_email("x@y.org")
