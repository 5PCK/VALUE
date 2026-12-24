"""Exact rational reconciliation engine (Task 5).

Classification done in Fraction space; no ambient Decimal context is
read or mutated. Missing is never treated as zero.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from fractions import Fraction
from typing import Mapping, Sequence

from value_analyser.importer.workbook_reader import ANNUAL, WorkbookExtraction, normalize_label

from .results import (
    DiagnosticIndex,
    InputStatus,
    ReconInput,
    ReconOutcome,
    ReconciliationResult,
    SourceDiagnostic,
)

MISSING_INPUT = "MISSING_INPUT"
RECONCILIATION_ROUNDING = "RECONCILIATION_ROUNDING"
RECONCILIATION_MISMATCH = "RECONCILIATION_MISMATCH"

TOTAL_LIABILITIES = "Total (liabilities side)"
TOTAL_ASSETS = "Total (assets side)"

# concept -> expected block (normalized heading)
CONCEPT_BLOCK: dict[str, str] = {}
for _c in ("Sales", "Raw Material Cost", "Change in Inventory", "Power and Fuel",
           "Other Mfr. Exp", "Employee Cost", "Selling and admin", "Other Expenses",
           "Other Income", "Depreciation", "Interest", "Profit before tax", "Tax", "Net profit"):
    CONCEPT_BLOCK[_c] = "profit & loss"
for _c in ("Equity Share Capital", "Reserves", "Borrowings", "Other Liabilities", "Other Assets",
           "Net Block", "Capital Work in Progress", "Investments",
           TOTAL_LIABILITIES, TOTAL_ASSETS, "Face value", "No. of Equity Shares"):
    CONCEPT_BLOCK[_c] = "balance sheet"
for _c in ("Cash from Operating Activity", "Cash from Investing Activity",
           "Cash from Financing Activity", "Net Cash Flow"):
    CONCEPT_BLOCK[_c] = "cash flow:"
del _c


def fraction_to_decimal(value: Fraction) -> Decimal:
    if value == 0:
        return Decimal("0")
    numerator, denominator = value.numerator, value.denominator
    twos = 0
    while denominator % 2 == 0:
        denominator //= 2
        twos += 1
    fives = 0
    while denominator % 5 == 0:
        denominator //= 5
        fives += 1
    if denominator != 1:
        raise ArithmeticError("recon: result is not a finite decimal")
    scale = max(twos, fives)
    scaled = numerator * (2 ** (scale - twos)) * (5 ** (scale - fives))
    sign = 1 if scaled < 0 else 0
    digits = tuple(int(ch) for ch in str(abs(scaled)))
    return Decimal((sign, digits, -scale))


def require_finite_decimal(value: object, name: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"recon: {name} must be Decimal, got {type(value).__name__}")
    if not value.is_finite():
        raise ValueError(f"recon: {name} must be finite, got {value!r}")
    return value


@dataclass(frozen=True, slots=True)
class CheckSpec:
    check_id: str
    k: int
    u: Decimal
    unit: str

    @property
    def bound_fraction(self) -> Fraction:
        return Fraction(self.k) * Fraction(self.u) / 2

    @property
    def bound(self) -> Decimal:
        return fraction_to_decimal(self.bound_fraction)


CHECKS: Mapping[str, CheckSpec] = {
    "V1": CheckSpec("V1", 12, Decimal("0.01"), "INR_CRORE"),
    "V2": CheckSpec("V2", 3, Decimal("0.01"), "INR_CRORE"),
    "V3a": CheckSpec("V3a", 5, Decimal("0.01"), "INR_CRORE"),
    "V3b": CheckSpec("V3b", 5, Decimal("0.01"), "INR_CRORE"),
    "V3c": CheckSpec("V3c", 2, Decimal("0.01"), "INR_CRORE"),
    "V4": CheckSpec("V4", 4, Decimal("0.01"), "INR_CRORE"),
    "V5": CheckSpec("V5", 1, Decimal("100000"), "INR"),
}

# Injectivity assert over expected concepts (normalized keys unique)
_seen: dict[str, str] = {}
for _concept in CONCEPT_BLOCK:
    _n = normalize_label(_concept)
    if _n in _seen:
        raise ValueError(f"internal: normalized concept collision {_n!r}")
    _seen[_n] = _concept
del _seen, _concept, _n


@dataclass(frozen=True, slots=True)
class Slot:
    concept: str
    role: str
    sign: int


def validate_extraction(extraction: WorkbookExtraction, period_end: date | None = None) -> None:
    seen = set()
    for obs in extraction.observations:
        key = obs.dataset_key()
        if key in seen:
            raise ValueError(f"recon: duplicate observation key {key!r}")
        seen.add(key)
        if obs.value is not None:
            require_finite_decimal(obs.value, "observation value")
    if period_end is not None and period_end not in extraction.periods:
        raise ValueError(f"recon: period_end {period_end.isoformat()} not in extraction.periods")


def _observation_map(extraction: WorkbookExtraction):
    return {o.dataset_key(): o for o in extraction.observations}


def _match_diagnostic(concept: str, period_end: date, diagnostics: DiagnosticIndex | None):
    """Return (status, diagnostic) for absent observation, per C5 rules."""
    if diagnostics is None:
        return InputStatus.CONCEPT_NOT_FOUND, None
    normalized = normalize_label(concept)
    # U-B special case first
    if concept in (TOTAL_LIABILITIES, TOTAL_ASSETS):
        d = diagnostics.ub_totals_unresolved()
        if d is not None:
            return InputStatus.CONCEPT_AMBIGUOUS, d
    allowed = ("DUPLICATE_LABEL", "AMBIGUOUS_LABEL")
    for candidates in (diagnostics.for_concept_period(normalized, period_end),
                       diagnostics.for_concept(normalized)):
        filtered = [d for d in candidates if d.reason_code in allowed]
        if filtered:
            d = filtered[0]
            status = InputStatus.CONCEPT_DUPLICATE if d.reason_code == "DUPLICATE_LABEL" else InputStatus.CONCEPT_AMBIGUOUS
            return status, d
    block = CONCEPT_BLOCK.get(concept)
    if block is not None and diagnostics.ambiguous_block_fact(block) is not None:
        return InputStatus.CONCEPT_AMBIGUOUS, None
    return InputStatus.CONCEPT_NOT_FOUND, None


def build_input(concept: str, role: str, sign: int, extraction: WorkbookExtraction,
                period_end: date, diagnostics: DiagnosticIndex | None,
                obs_map=None) -> ReconInput:
    if obs_map is None:
        obs_map = _observation_map(extraction)
    obs = obs_map.get((period_end, concept, ANNUAL))
    if obs is not None:
        if obs.value is not None:
            require_finite_decimal(obs.value, "observation value")
            status = InputStatus.PRESENT_NUMERIC
        elif obs.is_type_error:
            status = InputStatus.PRESENT_TYPE_ERROR
        else:
            status = InputStatus.PRESENT_MISSING
        return ReconInput(concept, role, sign, obs, status, None)
    status, diag = _match_diagnostic(concept, period_end, diagnostics)
    return ReconInput(concept, role, sign, None, status, diag)


def build_inputs(slots: Sequence[Slot], extraction, period_end, diagnostics) -> tuple[ReconInput, ...]:
    obs_map = _observation_map(extraction)
    return tuple(build_input(s.concept, s.role, s.sign, extraction, period_end, diagnostics, obs_map) for s in slots)


def _first_failing(inputs: Sequence[ReconInput]) -> ReconInput | None:
    for inp in inputs:
        if inp.derived_from:
            f = _first_failing(inp.derived_from)
            if f is not None:
                return f
            continue
        if inp.status is not InputStatus.PRESENT_NUMERIC:
            return inp
    return None


def _source_reason(inp: ReconInput) -> str:
    if inp.status is InputStatus.PRESENT_TYPE_ERROR:
        return (inp.observation.reason_code if inp.observation and inp.observation.reason_code else "NON_NUMERIC_VALUE")
    if inp.status is InputStatus.PRESENT_MISSING:
        if inp.observation and inp.observation.reason_code:
            return inp.observation.reason_code
        return MISSING_INPUT
    if inp.status is InputStatus.CONCEPT_AMBIGUOUS:
        return inp.diagnostic.reason_code if inp.diagnostic else "AMBIGUOUS_LABEL"
    if inp.status is InputStatus.CONCEPT_DUPLICATE:
        return inp.diagnostic.reason_code if inp.diagnostic else "DUPLICATE_LABEL"
    return MISSING_INPUT


def evaluate(spec: CheckSpec, period_end: date, inputs: tuple[ReconInput, ...],
             diff_fraction: Fraction | None) -> ReconciliationResult:
    failing = _first_failing(inputs)
    # diff_fraction None means caller could not compute (some input non-numeric)
    if failing is not None or diff_fraction is None:
        # find failing; if none (shouldn't happen) use MISSING_INPUT
        reason = _source_reason(failing) if failing else MISSING_INPUT
        return ReconciliationResult(
            check_id=spec.check_id, period_end=period_end, period_concept=ANNUAL,
            outcome=ReconOutcome.NOT_EVALUABLE, reason_code=reason,
            diff=None, bound=None, k=spec.k, u=spec.u, unit=spec.unit, inputs=inputs,
        )
    bound_f = spec.bound_fraction
    diff_dec = fraction_to_decimal(diff_fraction)
    bound_dec = fraction_to_decimal(bound_f)
    if diff_fraction == 0:
        outcome, reason = ReconOutcome.PASS, None
    elif abs(diff_fraction) <= bound_f:
        outcome, reason = ReconOutcome.ROUNDING, RECONCILIATION_ROUNDING
    else:
        outcome, reason = ReconOutcome.MISMATCH, RECONCILIATION_MISMATCH
    return ReconciliationResult(
        check_id=spec.check_id, period_end=period_end, period_concept=ANNUAL,
        outcome=outcome, reason_code=reason, diff=diff_dec, bound=bound_dec,
        k=spec.k, u=spec.u, unit=spec.unit, inputs=inputs,
    )


def numeric_fraction(inp: ReconInput) -> Fraction:
    assert inp.observation is not None and inp.observation.value is not None
    return Fraction(require_finite_decimal(inp.observation.value, "observation value"))


def signed_diff(inputs: Sequence[ReconInput]) -> Fraction | None:
    if any(i.status is not InputStatus.PRESENT_NUMERIC for i in inputs):
        return None
    total = Fraction(0)
    for i in inputs:
        total += i.sign * numeric_fraction(i)
    return total
