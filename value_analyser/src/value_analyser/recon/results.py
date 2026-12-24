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
        if self.sign not in (-1, 1):
            raise ValueError(f"ReconInput.sign must be -1 or +1, got {self.sign!r}")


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
        if self.outcome is ReconOutcome.NOT_EVALUABLE:
            if self.diff is not None or self.bound is not None:
                raise ValueError("NOT_EVALUABLE result must have diff and bound None")
        else:
            if self.diff is None or self.bound is None:
                raise ValueError("evaluated result must have diff and bound")


@dataclass(frozen=True, slots=True)
class V3Aggregate:
    period_end: date
    period_concept: str
    outcome: ReconOutcome
    components: tuple[ReconciliationResult, ReconciliationResult, ReconciliationResult]

    def __post_init__(self) -> None:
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


@dataclass(frozen=True, slots=True)
class AmbiguousBlockFact:
    heading: str
    first_row: int
    repeat_rows: tuple[int, ...]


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
        object.__setattr__(self, "diagnostics", tuple(sorted(self.diagnostics, key=_diag_sort_key)))
        object.__setattr__(self, "ambiguous_blocks", tuple(sorted(self.ambiguous_blocks, key=lambda f: f.heading)))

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
