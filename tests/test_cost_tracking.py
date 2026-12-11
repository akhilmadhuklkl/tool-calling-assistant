"""Tests for usage and cost tracking."""

import pytest

from app.core.cost_tracking import CostTracker, TokenPricing, UsageRecord


def test_token_pricing_estimates_cost():
    pricing = TokenPricing(input_per_million=5.0, output_per_million=15.0)

    cost = pricing.estimate(UsageRecord(input_tokens=100_000, output_tokens=20_000))

    assert cost == 0.8


def test_cost_tracker_aggregates_usage():
    tracker = CostTracker(TokenPricing(input_per_million=5.0, output_per_million=15.0))
    tracker.record(UsageRecord(input_tokens=100, output_tokens=50, tool_calls=1))
    tracker.record(UsageRecord(input_tokens=200, output_tokens=50, external_api_calls=1))

    assert tracker.usage.input_tokens == 300
    assert tracker.usage.output_tokens == 100
    assert tracker.usage.tool_calls == 1
    assert tracker.usage.external_api_calls == 1


def test_negative_usage_is_rejected():
    with pytest.raises(ValueError):
        UsageRecord(input_tokens=-1)
