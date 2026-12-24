"""VALUE annual metric calculators (Task 6, MD-VALUE v1.2).

C1 scope: exact-arithmetic helpers and result types only. The input
builder, CAGR, and the six calculators land in later checkpoints.
"""

from value_analyser.metrics.results import (
    ALLOWED_REASON_CODES,
    CrossCheckOutcome,
    InputPresence,
    InputTrace,
    MetricComputationError,
    MetricResult,
    MetricStatus,
    ScreenerComparisonTrace,
)

__all__ = [
    "ALLOWED_REASON_CODES",
    "CrossCheckOutcome",
    "InputPresence",
    "InputTrace",
    "MetricComputationError",
    "MetricResult",
    "MetricStatus",
    "ScreenerComparisonTrace",
]
