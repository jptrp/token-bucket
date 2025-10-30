import pytest
from token_bucket import TokenBucket, FakeClock


def test_initial_state_and_allow():
    clock = FakeClock(0.0)
    tb = TokenBucket(capacity=10.0, fill_rate=5.0, clock=clock)
    assert tb.available() == pytest.approx(10.0)
    assert tb.allow() is True
    assert tb.available() == pytest.approx(9.0)


def test_refill_and_capacity_clamp():
    clock = FakeClock(0.0)
    tb = TokenBucket(capacity=10.0, fill_rate=5.0, clock=clock)
    assert tb.allow(10.0) is True  # empty
    assert tb.allow(1.0) is False  # not enough
    clock.advance(1.0)  # +5 tokens
    assert tb.available() == pytest.approx(5.0)
    assert tb.allow(5.0) is True  # consume exactly
    assert tb.available() == pytest.approx(0.0)

    clock.advance(10.0)  # would add 50 but clamp to 10
    tb.allow(0.0)  # trigger refill via allow path
    assert tb.available() == pytest.approx(10.0)


def test_no_time_no_refill():
    clock = FakeClock(0.0)
    tb = TokenBucket(capacity=5.0, fill_rate=1.0, clock=clock)
    before = tb.available()
    tb.allow(0.0)  # no time advanced, no change
    assert tb.available() == pytest.approx(before)


def test_precise_boundary_behavior():
    clock = FakeClock(0.0)
    tb = TokenBucket(capacity=1.0, fill_rate=1.0, clock=clock)
    assert tb.allow(1.0) is True  # use up
    assert tb.allow(1.0) is False  # still zero
    clock.advance(1.0)  # exactly replenish 1
    assert tb.allow(1.0) is True  # should pass exactly at boundary
    assert tb.available() == pytest.approx(0.0)


def test_fractional_refill_and_multiple_small_steps():
    clock = FakeClock(0.0)
    tb = TokenBucket(capacity=10.0, fill_rate=2.0, clock=clock)
    assert tb.allow(10.0) is True  # empty
    for _ in range(10):  # advance in 0.1s steps: total 1.0s -> 2 tokens
        clock.advance(0.1)
        tb.allow(0.0)  # trigger refill
    assert tb.available() == pytest.approx(2.0)


def test_invalid_params():
    clock = FakeClock()
    with pytest.raises(ValueError):
        TokenBucket(capacity=0, fill_rate=1, clock=clock)
    with pytest.raises(ValueError):
        TokenBucket(capacity=1, fill_rate=0, clock=clock)


def test_negative_advance_disallowed():
    clock = FakeClock()
    with pytest.raises(ValueError):
        clock.advance(-1.0)


def test_zero_token_request_is_trivially_allowed():
    clock = FakeClock()
    tb = TokenBucket(capacity=1.0, fill_rate=1.0, clock=clock)
    assert tb.allow(0.0) is True
