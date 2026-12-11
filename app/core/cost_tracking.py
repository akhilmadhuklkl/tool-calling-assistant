"""Usage and estimated-cost tracking for assistant tasks."""

from dataclasses import dataclass


@dataclass(frozen=True)
class UsageRecord:
    """Token and tool usage for one assistant task."""

    input_tokens: int = 0
    output_tokens: int = 0
    tool_calls: int = 0
    external_api_calls: int = 0

    def __post_init__(self) -> None:
        if min(
            self.input_tokens,
            self.output_tokens,
            self.tool_calls,
            self.external_api_calls,
        ) < 0:
            raise ValueError("Usage values cannot be negative")


@dataclass(frozen=True)
class TokenPricing:
    """Price per one million input and output tokens."""

    input_per_million: float
    output_per_million: float

    def estimate(self, usage: UsageRecord) -> float:
        """Estimate model cost for a usage record."""

        return round(
            (usage.input_tokens / 1_000_000) * self.input_per_million
            + (usage.output_tokens / 1_000_000) * self.output_per_million,
            8,
        )


class CostTracker:
    """Aggregate usage and estimated cost across assistant tasks."""

    def __init__(self, pricing: TokenPricing) -> None:
        self.pricing = pricing
        self._usage = UsageRecord()

    def record(self, usage: UsageRecord) -> None:
        self._usage = UsageRecord(
            input_tokens=self._usage.input_tokens + usage.input_tokens,
            output_tokens=self._usage.output_tokens + usage.output_tokens,
            tool_calls=self._usage.tool_calls + usage.tool_calls,
            external_api_calls=self._usage.external_api_calls + usage.external_api_calls,
        )

    @property
    def usage(self) -> UsageRecord:
        return self._usage

    @property
    def estimated_cost(self) -> float:
        return self.pricing.estimate(self._usage)
