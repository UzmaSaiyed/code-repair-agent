from limiter import RateLimiter


def test_third_call_is_refused():
    limiter = RateLimiter(2, 10)
    assert [limiter.allow(0), limiter.allow(1), limiter.allow(2)] == [True, True, False]


def test_calls_are_allowed_again_later():
    limiter = RateLimiter(2, 10)
    limiter.allow(0)
    limiter.allow(1)
    assert limiter.allow(25)
