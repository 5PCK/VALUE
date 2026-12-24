"""Metric result types for VALUE Task 6 (MD-VALUE v1.2, PDA-9/11/17/18).

Types only: no calculation, no I/O. ``MetricResult`` constructor
invariants are split deliberately (see module tests):

* Structural / metric-agnostic checks live here (status/value pairing,
  PDA-11 warning justification, closed reason/basis vocabularies,
  ``period_concept == "annual"``, finite-Decimal typing).
* Metric-specific reasoning (which primary reason a calculator picks,
  sign-context label wording, companion figures, display places) is
  asserted by calculator tests, never by this constructor.

``InputTrace.cross_check`` is trace-data only: the PDA-9 status ladder
(in calculators) never reads it, and ``CROSS_CHECK_UNAVAILABLE`` is
deliberately not an ``InputPresence`` member (R-2).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from value_analyser.importer.workbook_reader import CellObservation
from value_analyser.recon.results import SourceDiagnostic

__all__ = [
    "ALLOWED_REASON_CODES",
    "BASIS_UNVERIFIED",
    "DIVISION_BY_ZERO",
    "CrossCheckOutcome",
    "InputPresence",
    "InputTrace",
    "MetricComputationError",
    "MetricResult",
    "MetricStatus",
    "ScreenerComparisonTrace",
]


class MetricComputationError(Exception):
    """Exact-arithmetic failure (PDA-18): underflow/subnormal/clamped
    flags, any trapped Decimal signal, or a non-finite result."""


class MetricStatus(StrEnum):
    VALID = "VALID"
    VALID_WITH_WARNING = "VALID_WITH_WARNING"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    NOT_MEANINGFUL = "NOT_MEANINGFUL"
    UNDEFINED = "UNDEFINED"
    # NOTE: NOT_EVALUABLE is a reconciliation outcome (Dictionary
    # §10.4.6), never a metric status; it maps to INSUFFICIENT_DATA
    # with RECONCILIATION_NOT_EVALUABLE at PDA-9 rung 3.


class InputPresence(StrEnum):
    """PDA-9 rung-1 presence vocabulary. TYPE_ERROR, AMBIGUOUS and
    DUPLICATE are distinct from blank and are never rendered as blank."""

    NUMERIC = "NUMERIC"
    BLANK_MISSING = "BLANK_MISSING"
    FORMULA_WITHOUT_CACHED_VALUE = "FORMULA_WITHOUT_CACHED_VALUE"
    TYPE_ERROR = "TYPE_ERROR"
    CONCEPT_NOT_FOUND = "CONCEPT_NOT_FOUND"
    AMBIGUOUS = "AMBIGUOUS"
    DUPLICATE = "DUPLICATE"
    PERIOD_MISSING = "PERIOD_MISSING"


class CrossCheckOutcome(StrEnum):
    """Diagnostic-only Task 3 cross-check outcome (R-2, PDA-13).

    AGREED: usable Task 3 row agrees with reader evidence.
    UNAVAILABLE: usable block, no Task 3 row, no ambiguity warning;
    reader classification stands, diagnostic-only.
    AMBIGUOUS_EVIDENCE: positive Task 3 ambiguity evidence exists.
    NOT_APPLICABLE: no usable cross-check required or possible
    (Quarters points, period-missing points, derived aggregates).
    """

    AGREED = "AGREED"
    UNAVAILABLE = "UNAVAILABLE"
    AMBIGUOUS_EVIDENCE = "AMBIGUOUS_EVIDENCE"
    NOT_APPLICABLE = "NOT_APPLICABLE"


# Closed §10.5 reason vocabulary (+ PDA-17 co-attachment). No invented codes.
MISSING_INPUT = "MISSING_INPUT"
MISSING_OPENING_BALANCE = "MISSING_OPENING_BALANCE"
RECONCILIATION_MISMATCH = "RECONCILIATION_MISMATCH"
RECONCILIATION_NOT_EVALUABLE = "RECONCILIATION_NOT_EVALUABLE"
RECONCILIATION_ROUNDING = "RECONCILIATION_ROUNDING"
DIVISION_BY_ZERO = "DIVISION_BY_ZERO"
NEGATIVE_DENOMINATOR = "NEGATIVE_DENOMINATOR"
CROSS_CONCEPT = "CROSS_CONCEPT"
BASIS_UNVERIFIED = "BASIS_UNVERIFIED"
WARNING_TRIGGER_UNRESOLVED = "WARNING_TRIGGER_UNRESOLVED"

ALLOWED_REASON_CODES = frozenset({
    MISSING_INPUT,
    MISSING_OPENING_BALANCE,
    RECONCILIATION_MISMATCH,
    RECONCILIATION_NOT_EVALUABLE,
    RECONCILIATION_ROUNDING,
    DIVISION_BY_ZERO,
    NEGATIVE_DENOMINATOR,
    CROSS_CONCEPT,
    BASIS_UNVERIFIED,
    WARNING_TRIGGER_UNRESOLVED,
})

_BASIS_VERIFICATION_STATUSES = frozenset({"VERIFIED", "UNVERIFIED", "DISPUTED"})
_STATEMENT_BASES = frozenset({"STANDALONE", "CONSOLIDATED", "UNKNOWN"})
_NUMERIC_STATUSES = frozenset({MetricStatus.VALID, MetricStatus.VALID_WITH_WARNING})


def _require_str_tuple(value: object, name: str) -> tuple[str, ...]:
    if isinstance(value, (str, bytes)) or not isinstance(value, (tuple, list)):
        raise TypeError(f"{name} must be a tuple or list, got {type(value).__name__}")
    items = tuple(value)
    for item in items:
        if not isinstance(item, str):
            raise TypeError(f"{name} elements must be str, got {type(item).__name__}")
    return items


def _check_finite_decimal(value: object, name: str) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be Decimal or None, got {type(value).__name__}")
    if not value.is_finite():
        raise ValueError(f"{name} must be finite, got {value!r}")
    return value


def _validate_value_pairing(status: MetricStatus, unrounded, display, owner: str) -> None:
    """MD-VALUE §§3.8/10.3: numeric headline iff VALID/VALID_WITH_WARNING.

    INSUFFICIENT_DATA / UNDEFINED / NOT_MEANINGFUL must carry no numeric
    headline values (companions such as absolute change live elsewhere).
    Negative and real-zero values are legitimate when present.
    """
    _check_finite_decimal(unrounded, f"{owner}.value_unrounded")
    _check_finite_decimal(display, f"{owner}.value_display")
    if (unrounded is None) != (display is None):
        raise ValueError(
            f"{owner}: value_unrounded and value_display must be both present or both None"
        )
    if status in _NUMERIC_STATUSES:
        if unrounded is None:
            raise ValueError(f"{owner}: status {status} requires numeric values")
    else:
        if unrounded is not None:
            raise ValueError(
                f"{owner}: status {status} must not carry numeric headline values"
            )


def _validate_reasons(reasons: tuple[str, ...], owner: str) -> None:
    for reason in reasons:
        if reason not in ALLOWED_REASON_CODES:
            raise ValueError(f"{owner}: unknown reason code {reason!r} (closed §10.5 set)")


@dataclass(frozen=True, slots=True)
class InputTrace:
    """One input point's provenance (PDA-9 rung 1, R-2 cross-check)."""

    concept: str
    role: str
    period_end: date | None
    presence: InputPresence
    value: Decimal | None
    observation: CellObservation | None = None
    diagnostics: tuple[SourceDiagnostic, ...] = ()
    derived_from: tuple["InputTrace", ...] = ()
    cross_check: CrossCheckOutcome = CrossCheckOutcome.NOT_APPLICABLE
    cross_check_detail: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.concept, str) or not self.concept:
            raise TypeError("InputTrace.concept must be a non-empty str")
        if not isinstance(self.role, str) or not self.role:
            raise TypeError("InputTrace.role must be a non-empty str")
        if self.period_end is not None and not isinstance(self.period_end, date):
            raise TypeError("InputTrace.period_end must be a date or None")
        if not isinstance(self.presence, InputPresence):
            raise TypeError(f"InputTrace.presence must be InputPresence, got {type(self.presence).__name__}")
        if not isinstance(self.cross_check, CrossCheckOutcome):
            raise TypeError(f"InputTrace.cross_check must be CrossCheckOutcome, got {type(self.cross_check).__name__}")
        if not isinstance(self.cross_check_detail, str):
            raise TypeError("InputTrace.cross_check_detail must be str")
        _check_finite_decimal(self.value, "InputTrace.value")
        if self.observation is not None and not isinstance(self.observation, CellObservation):
            raise TypeError("InputTrace.observation must be CellObservation or None")
        diags = tuple(self.diagnostics) if not isinstance(self.diagnostics, (str, bytes)) else None
        if diags is None or any(not isinstance(d, SourceDiagnostic) for d in diags):
            raise TypeError("InputTrace.diagnostics must be SourceDiagnostic elements")
        derived = tuple(self.derived_from) if not isinstance(self.derived_from, (str, bytes)) else None
        if derived is None or any(not isinstance(d, InputTrace) for d in derived):
            raise TypeError("InputTrace.derived_from must be InputTrace elements")
        object.__setattr__(self, "diagnostics", diags)
        object.__setattr__(self, "derived_from", derived)
        # Presence/value coherence: a numeric value exists iff presence is NUMERIC.
        if (self.value is not None) != (self.presence is InputPresence.NUMERIC):
            raise ValueError(
                "InputTrace: value must be present iff presence is NUMERIC"
            )
        # TYPE_ERROR / AMBIGUOUS / DUPLICATE are never an ordinary blank:
        # evidence (observation and/or diagnostic) must be retained.
        if self.presence in (InputPresence.TYPE_ERROR, InputPresence.AMBIGUOUS, InputPresence.DUPLICATE):
            if self.observation is None and not diags:
                raise ValueError(
                    f"InputTrace: presence {self.presence} requires an observation or diagnostic reference"
                )
        # R-2 cross-check invariants (trace-only; never affects presence/value).
        if self.cross_check is CrossCheckOutcome.UNAVAILABLE:
            if self.presence in (InputPresence.AMBIGUOUS, InputPresence.DUPLICATE):
                raise ValueError("InputTrace: UNAVAILABLE cross-check cannot accompany AMBIGUOUS/DUPLICATE presence")
            if not self.cross_check_detail:
                raise ValueError("InputTrace: UNAVAILABLE cross-check requires a non-empty detail")
        elif self.cross_check is CrossCheckOutcome.AMBIGUOUS_EVIDENCE:
            if not diags:
                raise ValueError("InputTrace: AMBIGUOUS_EVIDENCE cross-check requires a diagnostic reference")
        else:  # AGREED / NOT_APPLICABLE
            if self.cross_check_detail:
                raise ValueError(f"InputTrace: {self.cross_check} cross-check requires empty detail")


SCREENER_ROCE_LABEL = "Screener ROCE (comparison-only)"


@dataclass(frozen=True, slots=True)
class ScreenerComparisonTrace:
    """PDA-10 comparison-only ROCE sub-object. Trace-only: its status,
    reasons and value never alter the application ROCE result."""

    status: MetricStatus
    reasons: tuple[str, ...] = ()
    value_unrounded: Decimal | None = None
    value_display: Decimal | None = None
    inputs: tuple[InputTrace, ...] = ()
    label: str = SCREENER_ROCE_LABEL

    def __post_init__(self) -> None:
        if not isinstance(self.status, MetricStatus):
            raise TypeError(f"ScreenerComparisonTrace.status must be MetricStatus, got {type(self.status).__name__}")
        if self.label != SCREENER_ROCE_LABEL:
            raise ValueError(f"ScreenerComparisonTrace.label must be {SCREENER_ROCE_LABEL!r}")
        reasons = _require_str_tuple(self.reasons, "ScreenerComparisonTrace.reasons")
        _validate_reasons(reasons, "ScreenerComparisonTrace")
        object.__setattr__(self, "reasons", reasons)
        inputs = tuple(self.inputs) if not isinstance(self.inputs, (str, bytes)) else None
        if inputs is None or any(not isinstance(i, InputTrace) for i in inputs):
            raise TypeError("ScreenerComparisonTrace.inputs must be InputTrace elements")
        object.__setattr__(self, "inputs", inputs)
        _validate_value_pairing(self.status, self.value_unrounded, self.value_display, "ScreenerComparisonTrace")
        if self.status is MetricStatus.INSUFFICIENT_DATA and not reasons:
            raise ValueError("ScreenerComparisonTrace: INSUFFICIENT_DATA requires a reason")


@dataclass(frozen=True, slots=True)
class MetricResult:
    """One annual metric result with full §11 traceability fields.

    Constructor checks are structural only (see module docstring);
    metric-specific reason/label choices are calculator-test territory.
    """

    metric_id: str
    label: str
    period_end: date
    period_concept: str
    status: MetricStatus
    reasons: tuple[str, ...] = ()
    warning_labels: tuple[str, ...] = ()
    disclosures: tuple[str, ...] = ()
    value_unrounded: Decimal | None = None
    value_display: Decimal | None = None
    inputs: tuple[InputTrace, ...] = ()
    statement_basis: str = "UNKNOWN"
    basis_verification_status: str = "UNVERIFIED"
    evidence_scope: str = ""
    evidence_reference: str = ""
    asserted_unit: str | None = None
    spec_version: str = "MD-VALUE v1.2"
    screener_comparison: ScreenerComparisonTrace | None = None

    def __post_init__(self) -> None:
        # --- structural type checks ---
        if not isinstance(self.metric_id, str) or not self.metric_id:
            raise TypeError("MetricResult.metric_id must be a non-empty str")
        if not isinstance(self.label, str) or not self.label:
            raise TypeError("MetricResult.label must be a non-empty str")
        if not isinstance(self.period_end, date):
            raise TypeError("MetricResult.period_end must be a date")
        if not isinstance(self.status, MetricStatus):
            raise TypeError(f"MetricResult.status must be MetricStatus, got {type(self.status).__name__}")
        reasons = _require_str_tuple(self.reasons, "MetricResult.reasons")
        labels = _require_str_tuple(self.warning_labels, "MetricResult.warning_labels")
        disclosures = _require_str_tuple(self.disclosures, "MetricResult.disclosures")
        object.__setattr__(self, "reasons", reasons)
        object.__setattr__(self, "warning_labels", labels)
        object.__setattr__(self, "disclosures", disclosures)
        inputs = tuple(self.inputs) if not isinstance(self.inputs, (str, bytes)) else None
        if inputs is None or any(not isinstance(i, InputTrace) for i in inputs):
            raise TypeError("MetricResult.inputs must be InputTrace elements")
        object.__setattr__(self, "inputs", inputs)
        if self.screener_comparison is not None and not isinstance(
            self.screener_comparison, ScreenerComparisonTrace
        ):
            raise TypeError("MetricResult.screener_comparison must be ScreenerComparisonTrace or None")
        # --- closed vocabularies ---
        if self.period_concept != "annual":
            raise ValueError(f"MetricResult.period_concept must be exactly 'annual', got {self.period_concept!r}")
        _validate_reasons(reasons, "MetricResult")
        if not isinstance(self.statement_basis, str):
            raise TypeError("MetricResult.statement_basis must be str")
        if self.statement_basis not in _STATEMENT_BASES:
            raise ValueError(f"MetricResult.statement_basis must be one of {sorted(_STATEMENT_BASES)}, got {self.statement_basis!r}")
        if not isinstance(self.basis_verification_status, str):
            raise TypeError("MetricResult.basis_verification_status must be str")
        if self.basis_verification_status not in _BASIS_VERIFICATION_STATUSES:
            raise ValueError(
                f"MetricResult.basis_verification_status must be one of "
                f"{sorted(_BASIS_VERIFICATION_STATUSES)}, got {self.basis_verification_status!r}"
            )
        for name in ("evidence_scope", "evidence_reference", "spec_version"):
            if not isinstance(getattr(self, name), str):
                raise TypeError(f"MetricResult.{name} must be str")
        if self.asserted_unit is not None and not isinstance(self.asserted_unit, str):
            raise TypeError("MetricResult.asserted_unit must be str or None")
        # --- value-presence pairing (separate from status validation) ---
        _validate_value_pairing(self.status, self.value_unrounded, self.value_display, "MetricResult")
        # --- status/reason coherence (structural subset only) ---
        if self.status is MetricStatus.INSUFFICIENT_DATA and not reasons:
            raise ValueError("MetricResult: INSUFFICIENT_DATA requires a primary reason")
        if self.status is MetricStatus.UNDEFINED and DIVISION_BY_ZERO not in reasons:
            raise ValueError("MetricResult: UNDEFINED requires DIVISION_BY_ZERO reason")
        # --- PDA-11: empty effective reasons need a label or disclosure.
        # BASIS_UNVERIFIED (PDA-17) is provenance metadata and never
        # satisfies this alone, nor creates VALID_WITH_WARNING.
        if self.status is MetricStatus.VALID_WITH_WARNING:
            effective = tuple(r for r in reasons if r != BASIS_UNVERIFIED)
            if not effective and not labels and not disclosures:
                raise ValueError(
                    "MetricResult: VALID_WITH_WARNING with no effective §10.5 reasons "
                    "requires a warning label or disclosure (PDA-11)"
                )
