from validate import is_valid_email


def test_normal_address():
    assert is_valid_email("asha@example.com")


def test_missing_domain():
    assert not is_valid_email("asha@")
