"""Reconciliation engine V1-V5 (Task 5, Phase 3a Option A annual only)."""

from .engine import CHECKS, CheckSpec
from .results import (
    SEVERITY_RANK,
    AmbiguousBlockFact,
    DiagnosticIndex,
    InputStatus,
    ReconInput,
    ReconOutcome,
    ReconciliationResult,
    SourceDiagnostic,
    V3Aggregate,
)
from .runner import run_all_reconciliations
from .v1 import run_v1
from .v2 import run_v2
from .v3 import run_v3, run_v3a, run_v3b, run_v3c
from .v4 import run_v4
from .v5 import run_v5

__all__ = [
    "CHECKS", "CheckSpec", "SEVERITY_RANK", "AmbiguousBlockFact", "DiagnosticIndex",
    "InputStatus", "ReconInput", "ReconOutcome", "ReconciliationResult",
    "SourceDiagnostic", "V3Aggregate", "run_all_reconciliations",
    "run_v1", "run_v2", "run_v3", "run_v3a", "run_v3b", "run_v3c", "run_v4", "run_v5",
]
