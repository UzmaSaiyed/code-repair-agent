from limiter import RateLimiter


def test_call_exactly_one_window_ago_has_expired():
    limiter = RateLimiter(1, 10)
    assert limiter.allow(0)
    assert limiter.allow(10)


def test_call_just_inside_the_window_still_counts():
    limiter = RateLimiter(1, 10)
    assert limiter.allow(0)
    assert not limiter.allow(9.5)


def test_refused_calls_are_not_counted():
    limiter = RateLimiter(1, 10)
    limiter.allow(0)
    limiter.allow(1)
    assert limiter.allow(10)
