from app.rate_limiter import RateLimiter


def test_allows_up_to_capacity():
    rl = RateLimiter(capacity=3, refill_per_sec=0)
    assert rl.allow("client1") is True
    assert rl.allow("client1") is True
    assert rl.allow("client1") is True
    assert rl.allow("client1") is False


def test_separate_buckets_per_key():
    rl = RateLimiter(capacity=1, refill_per_sec=0)
    assert rl.allow("a") is True
    assert rl.allow("b") is True
    assert rl.allow("a") is False
