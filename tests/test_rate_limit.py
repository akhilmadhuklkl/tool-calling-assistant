"""Tests for incoming-message rate limiting."""

import pytest

from app.core.rate_limit import InMemoryRateLimiter


def test_rate_limiter_blocks_after_limit():
    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60)

    assert limiter.allow("whatsapp:user-1", now=100) is True
    assert limiter.allow("whatsapp:user-1", now=101) is True
    assert limiter.allow("whatsapp:user-1", now=102) is False


def test_rate_limiter_allows_request_after_window():
    limiter = InMemoryRateLimiter(max_requests=1, window_seconds=60)

    assert limiter.allow("instagram:user-1", now=100) is True
    assert limiter.allow("instagram:user-1", now=161) is True


def test_rate_limits_are_isolated_by_identity():
    limiter = InMemoryRateLimiter(max_requests=1, window_seconds=60)

    assert limiter.allow("whatsapp:user-1", now=100) is True
    assert limiter.allow("instagram:user-1", now=100) is True


def test_rate_limiter_rejects_invalid_configuration():
    with pytest.raises(ValueError):
        InMemoryRateLimiter(max_requests=0)

