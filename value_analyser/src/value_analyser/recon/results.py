"""Recon result types, diagnostic snapshots/index (Task 5, immutable)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING, Sequence

if TYPE_CHECKING:
    from value_analyser.importer.workbook_reader import CellObservation
    from value_analyser.importer.labels import BlockIdentification, LabelResolution
    from value_analyser.importer.workbook_reader import WorkbookExtraction

from value_analyser.importer.workbook_reader import CellObservation as _CellObservation
from value_analyser.importer.workbook_reader import ReaderWarning as _ReaderWarning
from value_analyser.importer.labels import LabelWarning as _LabelWarning


def _require_tuple(value, elem_type, name):
    if isinstance(value, (str, bytes)) or not isinstance(value, (tuple, list)):
        raise TypeError(f"{name} must be a tuple or list, got {type(value).__name__}")
    items = tuple(value)
    for item in items:
        if not isinstance(item, elem_type):
            raise TypeError(f"{name} elements must be {elem_type.__name__}, got {type(item).__name__}")
    return items


def _finite_decimal(value, name):
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be Decimal, got {type(value).__name__}")
    if not value.is_finite():
        raise ValueError(f"{name} must be finite, got {value!r}")
    return value


class ReconOutcome(StrEnum):
    PASS = "PASS"
    ROUNDING = "ROUNDING"
    MISMATCH = "MISMATCH"
    NOT_EVALUABLE = "NOT_EVALUABLE"


class InputStatus(StrEnum):
    PRESENT_NUMERIC = "PRESENT_NUMERIC"
    PRESENT_MISSING = "PRESENT_MISSING"
    PRESENT_TYPE_ERROR = "PRESENT_TYPE_ERROR"
    CONCEPT_NOT_FOUND = "CONCEPT_NOT_FOUND"
    CONCEPT_AMBIGUOUS = "CONCEPT_AMBIGUOUS"
    CONCEPT_DUPLICATE = "CONCEPT_DUPLICATE"


SEVERITY_RANK = {
    ReconOutcome.PASS: 0,
    ReconOutcome.ROUNDING: 1,
    ReconOutcome.NOT_EVALUABLE: 2,
    ReconOutcome.MISMATCH: 3,
}


def _worst(outcomes: Sequence[ReconOutcome]) -> ReconOutcome:
    return max(outcomes, key=lambda o: SEVERITY_RANK[o]) if outcomes else ReconOutcome.PASS


@dataclass(frozen=True, slots=True)
class ReconInput:
    concept: str
    role: str
    sign: int
    observation: "CellObservation | None"
    status: InputStatus
    diagnostic: "SourceDiagnostic | None" = None
    derived_from: tuple["ReconInput", ...] = ()

    def __post_init__(self) -> None:
        if isinstance(self.sign, bool) or self.sign not in (-1, 1):
            raise ValueError(f"ReconInput.sign must be -1 or +1, got {self.sign!r}")
        if not isinstance(self.observation, (_CellObservation, type(None))):
            raise TypeError(f"ReconInput.observation must be CellObservation or None, got {type(self.observation).__name__}")
        if not isinstance(self.status, InputStatus):
            raise TypeError(f"ReconInput.status must be InputStatus, got {type(self.status).__name__}")
        if self.diagnostic is not None and not isinstance(self.diagnostic, SourceDiagnostic):
            raise TypeError("ReconInput.diagnostic must be SourceDiagnostic or None")
        object.__setattr__(self, "derived_from", _require_tuple(self.derived_from, ReconInput, "derived_from"))


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    check_id: str
    period_end: date
    period_concept: str
    outcome: ReconOutcome
    reason_code: str | None
    diff: Decimal | None
    bound: Decimal | None
    k: int
    u: Decimal
    unit: str
    inputs: tuple[ReconInput, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.outcome, ReconOutcome):
            raise TypeError(f"ReconciliationResult.outcome must be ReconOutcome, got {type(self.outcome).__name__}")
        if isinstance(self.k, bool) or not isinstance(self.k, int) or self.k <= 0:
            raise ValueError(f"ReconciliationResult.k must be a positive int, got {self.k!r}")
        _finite_decimal(self.u, "u")
        if self.u <= 0:
            raise ValueError("ReconciliationResult.u must be positive")
        object.__setattr__(self, "inputs", _require_tuple(self.inputs, ReconInput, "inputs"))
        if self.outcome is ReconOutcome.NOT_EVALUABLE:
            if self.diff is not None or self.bound is not None:
                raise ValueError("NOT_EVALUABLE result must have diff and bound None")
        else:
            if self.diff is None or self.bound is None:
                raise ValueError("evaluated result must have diff and bound")
            _finite_decimal(self.diff, "diff")
            _finite_decimal(self.bound, "bound")
            if self.bound < 0:
                raise ValueError("ReconciliationResult.bound must be >= 0")
            ad = abs(self.diff)
            if self.outcome is ReconOutcome.PASS and self.diff != 0:
                raise ValueError("PASS result must have zero diff")
            if self.outcome is ReconOutcome.ROUNDING and not (0 < ad <= self.bound):
                raise ValueError("ROUNDING result must have 0 < |diff| <= bound")
            if self.outcome is ReconOutcome.MISMATCH and not (ad > self.bound):
                raise ValueError("MISMATCH result must have |diff| > bound")


@dataclass(frozen=True, slots=True)
class V3Aggregate:
    period_end: date
    period_concept: str
    outcome: ReconOutcome
    components: tuple[ReconciliationResult, ReconciliationResult, ReconciliationResult]

    def __post_init__(self) -> None:
        object.__setattr__(self, "components", _require_tuple(self.components, ReconciliationResult, "components"))
        if not isinstance(self.outcome, ReconOutcome):
            raise TypeError(f"V3Aggregate.outcome must be ReconOutcome, got {type(self.outcome).__name__}")
        if len(self.components) != 3:
            raise ValueError("V3Aggregate requires exactly 3 components (V3a, V3b, V3c)")
        expected = ("V3a", "V3b", "V3c")
        for comp, exp in zip(self.components, expected):
            if comp.check_id != exp:
                raise ValueError(f"V3Aggregate component order must be {expected}, got {comp.check_id!r}")
            if comp.period_end != self.period_end or comp.period_concept != self.period_concept:
                raise ValueError("V3Aggregate components must share period_end/period_concept")
        if self.outcome != _worst(tuple(c.outcome for c in self.components)):
            raise ValueError("V3Aggregate outcome must be worst-of components (MISMATCH>NOT_EVALUABLE>ROUNDING>PASS)")


@dataclass(frozen=True, slots=True)
class SourceDiagnostic:
    reason_code: str
    source: str
    detail: str
    block: str | None
    concept_reported: str | None
    period_end: date | None
    row: int | None
    reference: object

    def __post_init__(self) -> None:
        if not isinstance(self.reference, (_ReaderWarning, _LabelWarning)):
            raise TypeError(
                f"SourceDiagnostic.reference must be ReaderWarning or LabelWarning, got {type(self.reference).__name__}"
            )
        if self.source not in ("reader", "labels"):
            raise ValueError(f"SourceDiagnostic.source must be 'reader' or 'labels', got {self.source!r}")
        if self.source == "reader" and not isinstance(self.reference, _ReaderWarning):
            raise TypeError("SourceDiagnostic source='reader' requires a ReaderWarning reference")
        if self.source == "labels" and not isinstance(self.reference, _LabelWarning):
            raise TypeError("SourceDiagnostic source='labels' requires a LabelWarning reference")
        if self.period_end is not None and not isinstance(self.period_end, date):
            raise TypeError("SourceDiagnostic.period_end must be date or None")
        if self.row is not None and (isinstance(self.row, bool) or not isinstance(self.row, int)):
            raise TypeError("SourceDiagnostic.row must be int or None")


@dataclass(frozen=True, slots=True)
class AmbiguousBlockFact:
    heading: str
    first_row: int
    repeat_rows: tuple[int, ...]

    def __post_init__(self) -> None:
        rows = _require_tuple(self.repeat_rows, int, "repeat_rows")
        for r in rows:
            if isinstance(r, bool):
                raise TypeError("AmbiguousBlockFact.repeat_rows must contain int, not bool")
        object.__setattr__(self, "repeat_rows", rows)


def _make_v3_aggregate(v3a, v3b, v3c) -> "V3Aggregate":
    """Internal helper: build V3Aggregate from exactly three existing results."""
    for name, comp in (("v3a", v3a), ("v3b", v3b), ("v3c", v3c)):
        if not isinstance(comp, ReconciliationResult):
            raise TypeError(f"{name} must be ReconciliationResult, got {type(comp).__name__}")
    outcome = _worst((v3a.outcome, v3b.outcome, v3c.outcome))
    return V3Aggregate(period_end=v3a.period_end, period_concept=v3a.period_concept,
                       outcome=outcome, components=(v3a, v3b, v3c))


def _diag_sort_key(d: SourceDiagnostic):
    return (
        d.concept_reported or "",
        d.period_end or date.min,
        d.source,
        d.reason_code,
        d.row if d.row is not None else -1,
        d.detail,
    )


@dataclass(frozen=True, slots=True)
class DiagnosticIndex:
    diagnostics: tuple[SourceDiagnostic, ...] = ()
    ambiguous_blocks: tuple[AmbiguousBlockFact, ...] = ()

    def __post_init__(self) -> None:
        diags = _require_tuple(self.diagnostics, SourceDiagnostic, "diagnostics")
        facts = _require_tuple(self.ambiguous_blocks, AmbiguousBlockFact, "ambiguous_blocks")
        object.__setattr__(self, "diagnostics", tuple(sorted(diags, key=_diag_sort_key)))
        object.__setattr__(self, "ambiguous_blocks", tuple(sorted(facts, key=lambda f: f.heading)))

    @classmethod
    def from_reader(cls, extraction: "WorkbookExtraction") -> "DiagnosticIndex":
        diags = tuple(
            SourceDiagnostic(
                reason_code=w.reason_code, source="reader", detail=w.detail,
                block=w.block, concept_reported=w.concept, period_end=w.period_end,
                row=None, reference=w,
            )
            for w in extraction.warnings
        )
        return cls(diagnostics=diags)

    @classmethod
    def from_reader_and_labels(
        cls,
        extraction: "WorkbookExtraction",
        block_identification: "BlockIdentification",
        label_resolutions: Sequence["LabelResolution"],
    ) -> "DiagnosticIndex":
        diags = [
            SourceDiagnostic(
                reason_code=w.reason_code, source="reader", detail=w.detail,
                block=w.block, concept_reported=w.concept, period_end=w.period_end,
                row=None, reference=w,
            )
            for w in extraction.warnings
        ]
        label_warnings = list(block_identification.warnings)
        for res in label_resolutions:
            label_warnings.extend(res.warnings)
        for w in label_warnings:
            diags.append(SourceDiagnostic(
                reason_code=w.reason_code, source="labels", detail=w.detail,
                block=w.block, concept_reported=w.concept, period_end=None,
                row=w.row, reference=w,
            ))
        facts = []
        dup_by_heading: dict[str, list[int]] = {}
        for row, heading, _first in block_identification.duplicate_headings:
            dup_by_heading.setdefault(heading, []).append(row)
        for heading in block_identification.ambiguous_blocks:
            info = block_identification.blocks.get(heading)
            if info is None:
                continue
            facts.append(AmbiguousBlockFact(
                heading=heading, first_row=info.heading_row,
                repeat_rows=tuple(sorted(dup_by_heading.get(heading, ()))),
            ))
        return cls(diagnostics=tuple(diags), ambiguous_blocks=tuple(facts))

    # Queries (pure, in stored sorted order)
    def for_concept_period(self, normalized_concept: str, period_end: date) -> tuple[SourceDiagnostic, ...]:
        from value_analyser.importer.workbook_reader import normalize_label
        return tuple(d for d in self.diagnostics
                     if d.period_end == period_end and d.concept_reported is not None
                     and normalize_label(d.concept_reported) == normalized_concept)

    def for_concept(self, normalized_concept: str) -> tuple[SourceDiagnostic, ...]:
        from value_analyser.importer.workbook_reader import normalize_label
        return tuple(d for d in self.diagnostics
                     if d.period_end is None and d.concept_reported is not None
                     and normalize_label(d.concept_reported) == normalized_concept)

    def ub_totals_unresolved(self) -> "SourceDiagnostic | None":
        cands = [d for d in self.diagnostics
                 if d.concept_reported == "total" and d.block == "balance sheet"
                 and d.reason_code in ("AMBIGUOUS_LABEL", "DUPLICATE_LABEL")]
        if not cands:
            return None
        for d in cands:
            if d.reason_code == "AMBIGUOUS_LABEL":
                return d
        return cands[0]

    def ambiguous_block_fact(self, heading: str) -> "AmbiguousBlockFact | None":
        for f in self.ambiguous_blocks:
            if f.heading == heading:
                return f
        return None
