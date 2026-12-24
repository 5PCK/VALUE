"""Immutable reader snapshot and extraction binding (Gate D, PDA-13).

Implements the PDA-13 approved policy's Gate D portion: the reader
retains, as part of the same operation that produces a
``WorkbookExtraction``, an immutable ``ExtractionSnapshot`` bound to
that extraction by a unique per-operation capability object.

Binding model (proves pairing, not cryptographic security):

- Each extraction operation creates a fresh capability object
  (``object()``) and stores the *identical* object on both the
  snapshot and the extraction. ``WorkbookExtraction.__post_init__``
  verifies capability *identity* (``is``), so two extractions with
  identical visible identity fields (workbook hash, sheet, periods)
  cannot exchange snapshots undetected, and hand-constructed
  snapshots (capability ``None``) can never bind.
- This protects against accidental caller substitution of evidence.
  In-process code can call the private minting helpers; that is a
  code-review-visible act, not a capability the production builder
  accepts (the builder takes no snapshot parameter).
- Anything failing binding/provenance validation raises
  ``MetricInputError`` with the single closed code
  ``PROVENANCE_MISMATCH``; the failed check is named in ``detail``.
  Provenance failures are never downgraded to missing/ambiguous.
- Structurally malformed snapshot *data* (wrong types, bad formats,
  duplicate rows, misaligned mappings) raises plain
  ``TypeError``/``ValueError`` from snapshot construction — distinct
  from provenance failure between two well-formed objects.

This module performs no I/O, no Task 3 recomputation, no ambiguity
classification, and no metric calculation (builder concerns, Task 6).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

__all__ = [
    "PROVENANCE_MISMATCH",
    "BlockBoundarySnapshot",
    "ExtractionSnapshot",
    "LabelRowSnapshot",
    "MetricInputError",
    "validate_snapshot_provenance",
]

_PROVENANCE_MISMATCH = "PROVENANCE_MISMATCH"
PROVENANCE_MISMATCH = _PROVENANCE_MISMATCH
_SHA256_RE = re.compile(r"[0-9a-f]{64}")


# --------------------------------------------------------------------------
# Error contract (closed: PROVENANCE_MISMATCH is the only recognised code)
# --------------------------------------------------------------------------


class MetricInputError(ValueError):
    """Provenance/binding failure of an extraction bundle (PDA-13).

    Carries a stable ``code`` plus human-readable ``detail`` naming the
    failed check. The code set is closed: only ``PROVENANCE_MISMATCH``
    is recognised; any other code is rejected at construction.
    """

    def __init__(self, code: str, detail: str = "") -> None:
        if code != _PROVENANCE_MISMATCH:
            raise ValueError(
                f"MetricInputError: unsupported code {code!r}; "
                f"the only recognised code is {_PROVENANCE_MISMATCH!r}"
            )
        if not isinstance(detail, str):
            raise TypeError(
                f"MetricInputError detail must be str, got {type(detail).__name__}"
            )
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


# --------------------------------------------------------------------------
# Structural validation helpers (plain TypeError/ValueError - NOT provenance)
# --------------------------------------------------------------------------


def _require_int(name: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be int, got {type(value).__name__}")
    return value


def _require_str(name: str, value: object) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str, got {type(value).__name__}")
    return value


def _require_date(name: str, value: object) -> date:
    if not isinstance(value, date) or isinstance(value, bool):
        raise TypeError(f"{name} must be a date, got {type(value).__name__}")
    return value


def _require_sorted_unique_ints(name: str, value: object) -> tuple[int, ...]:
    if not isinstance(value, tuple):
        raise TypeError(f"{name} must be a tuple, got {type(value).__name__}")
    for item in value:
        _require_int(name, item)
    if tuple(sorted(value)) != value or len(set(value)) != len(value):
        raise ValueError(f"{name} must be strictly increasing with no duplicates")
    return value


def _require_column_map(name: str, value: object) -> tuple[tuple[int, date], ...]:
    if not isinstance(value, tuple):
        raise TypeError(f"{name} must be a tuple, got {type(value).__name__}")
    columns: list[int] = []
    for pair in value:
        if not isinstance(pair, tuple) or len(pair) != 2:
            raise TypeError(f"{name} entries must be (column, period) tuples")
        column, period = pair
        _require_int(f"{name} column", column)
        _require_date(f"{name} period", period)
        columns.append(column)
    if columns != sorted(columns) or len(set(columns)) != len(columns):
        raise ValueError(f"{name} columns must be strictly increasing with no duplicates")
    return value


# --------------------------------------------------------------------------
# Snapshot records (deeply immutable: frozen + tuples of frozen records)
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LabelRowSnapshot:
    """One column-A label row retained from the reader operation."""

    row: int
    raw_label: str
    normalized_label: str  # reader's normalize_label output, copied at capture
    heading_styled: bool  # column-A cell carries a heading (bold) style (C3)

    def __post_init__(self) -> None:
        _require_int("LabelRowSnapshot.row", self.row)
        _require_str("LabelRowSnapshot.raw_label", self.raw_label)
        _require_str("LabelRowSnapshot.normalized_label", self.normalized_label)
        if not isinstance(self.heading_styled, bool):
            raise TypeError(
                f"LabelRowSnapshot.heading_styled must be bool, "
                f"got {type(self.heading_styled).__name__}"
            )


@dataclass(frozen=True, slots=True)
class BlockBoundarySnapshot:
    """One heading-delimited block boundary retained from the reader."""

    heading_normalized: str  # canonical heading
    heading_row: int
    rows: tuple[int, ...]  # sorted data rows (excl. heading row)
    report_date_row: int | None  # None for Quarters (never mapped)
    period_by_column: tuple[tuple[int, date], ...]  # sorted; () for Quarters

    def __post_init__(self) -> None:
        _require_str("BlockBoundarySnapshot.heading_normalized", self.heading_normalized)
        if self.heading_normalized == "":
            raise ValueError("BlockBoundarySnapshot.heading_normalized must be non-empty")
        _require_int("BlockBoundarySnapshot.heading_row", self.heading_row)
        _require_sorted_unique_ints("BlockBoundarySnapshot.rows", self.rows)
        if self.report_date_row is not None:
            _require_int("BlockBoundarySnapshot.report_date_row", self.report_date_row)
        _require_column_map("BlockBoundarySnapshot.period_by_column", self.period_by_column)


@dataclass(frozen=True, slots=True)
class ExtractionSnapshot:
    """Immutable retained evidence of one reader operation.

    ``periods`` and ``period_to_column`` are deliberately redundant:
    PDA-13 retains both, and cross-field agreement makes tampering
    detectable by check rather than by recomputation. The private
    ``_capability`` field binds this snapshot to exactly one
    ``WorkbookExtraction`` (identity, not equality); it is excluded
    from ``repr`` and equality and is never exported.
    """

    workbook_sha256: str
    sheet_name: str
    periods: tuple[date, ...]
    period_to_column: tuple[tuple[int, date], ...]
    block_boundaries: tuple[BlockBoundarySnapshot, ...]
    label_rows: tuple[LabelRowSnapshot, ...]
    _capability: object = field(default=None, compare=False, repr=False)

    def __post_init__(self) -> None:
        _require_str("ExtractionSnapshot.workbook_sha256", self.workbook_sha256)
        if _SHA256_RE.fullmatch(self.workbook_sha256) is None:
            raise ValueError(
                "ExtractionSnapshot.workbook_sha256 must be exactly 64 "
                f"lowercase hexadecimal characters, got {self.workbook_sha256!r}"
            )
        _require_str("ExtractionSnapshot.sheet_name", self.sheet_name)
        if self.sheet_name == "":
            raise ValueError("ExtractionSnapshot.sheet_name must be non-empty")
        if not isinstance(self.periods, tuple):
            raise TypeError("ExtractionSnapshot.periods must be a tuple")
        for period in self.periods:
            _require_date("ExtractionSnapshot.periods entry", period)
        _require_column_map("ExtractionSnapshot.period_to_column", self.period_to_column)
        if tuple(period for _, period in self.period_to_column) != self.periods:
            raise ValueError(
                "ExtractionSnapshot.period_to_column period sequence must "
                "equal periods (alignment consistency)"
            )
        if not isinstance(self.block_boundaries, tuple):
            raise TypeError("ExtractionSnapshot.block_boundaries must be a tuple")
        headings: list[str] = []
        for boundary in self.block_boundaries:
            if not isinstance(boundary, BlockBoundarySnapshot):
                raise TypeError(
                    "ExtractionSnapshot.block_boundaries entries must be "
                    f"BlockBoundarySnapshot, got {type(boundary).__name__}"
                )
            headings.append(boundary.heading_normalized)
            if tuple(period for _, period in boundary.period_by_column) not in (
                self.periods,
                (),
            ):
                raise ValueError(
                    f"block boundary {boundary.heading_normalized!r} "
                    "period_by_column periods must equal snapshot periods or be empty"
                )
        if len(set(headings)) != len(headings):
            raise ValueError("ExtractionSnapshot.block_boundaries headings must be unique")
        if not isinstance(self.label_rows, tuple):
            raise TypeError("ExtractionSnapshot.label_rows must be a tuple")
        rows: list[int] = []
        for label_row in self.label_rows:
            if not isinstance(label_row, LabelRowSnapshot):
                raise TypeError(
                    "ExtractionSnapshot.label_rows entries must be "
                    f"LabelRowSnapshot, got {type(label_row).__name__}"
                )
            rows.append(label_row.row)
        if rows != sorted(rows) or len(set(rows)) != len(rows):
            raise ValueError(
                "ExtractionSnapshot.label_rows rows must be strictly "
                "increasing with no duplicates"
            )


# --------------------------------------------------------------------------
# Minting (private): the reader and private test helpers only.
# Not exported in __all__; calling these is a deliberate, review-visible act.
# --------------------------------------------------------------------------


def _new_capability() -> object:
    """Return a fresh, unique capability object for one extraction operation."""
    return object()


def _mint_snapshot(
    *,
    workbook_sha256: str,
    sheet_name: str,
    periods: tuple[date, ...],
    period_to_column: tuple[tuple[int, date], ...],
    block_boundaries: tuple[BlockBoundarySnapshot, ...],
    label_rows: tuple[LabelRowSnapshot, ...],
    capability: object,
) -> ExtractionSnapshot:
    """Create a snapshot carrying ``capability`` (pairing, not authorship)."""
    return ExtractionSnapshot(
        workbook_sha256=workbook_sha256,
        sheet_name=sheet_name,
        periods=periods,
        period_to_column=period_to_column,
        block_boundaries=block_boundaries,
        label_rows=label_rows,
        _capability=capability,
    )


# --------------------------------------------------------------------------
# Identity validation (Gate D boundary: no Task 3 work, no dataset object)
# --------------------------------------------------------------------------


def validate_snapshot_provenance(
    extraction: "object", *, expected_workbook_sha256: str
) -> ExtractionSnapshot:
    """Return the extraction's bound snapshot iff identity agrees.

    Checks (any failure -> ``MetricInputError``/``PROVENANCE_MISMATCH``):
    capability present and identical between extraction and snapshot;
    ``expected_workbook_sha256`` equals both the snapshot's and the
    extraction's workbook hash; sheet and periods agreement holds.
    (Construction already enforces these; this re-assertion is the
    explicit production gate the future builder calls first.)
    """
    snapshot = getattr(extraction, "snapshot", None)
    if not isinstance(snapshot, ExtractionSnapshot):
        raise MetricInputError(
            PROVENANCE_MISMATCH,
            "extraction does not carry an ExtractionSnapshot",
        )
    capability = getattr(extraction, "_capability", None)
    if capability is None or snapshot._capability is not capability:
        raise MetricInputError(
            PROVENANCE_MISMATCH,
            "snapshot capability does not match extraction capability "
            "(snapshot was not minted for this extraction)",
        )
    if snapshot.workbook_sha256 != expected_workbook_sha256:
        raise MetricInputError(
            PROVENANCE_MISMATCH,
            f"dataset identity mismatch: expected workbook_sha256 "
            f"{expected_workbook_sha256!r}, snapshot carries "
            f"{snapshot.workbook_sha256!r}",
        )
    if snapshot.workbook_sha256 != extraction.workbook_sha256:
        raise MetricInputError(
            PROVENANCE_MISMATCH,
            "workbook hash mismatch between snapshot and extraction",
        )
    if snapshot.sheet_name != extraction.sheet_name:
        raise MetricInputError(
            PROVENANCE_MISMATCH, "sheet mismatch between snapshot and extraction"
        )
    if snapshot.periods != extraction.periods:
        raise MetricInputError(
            PROVENANCE_MISMATCH, "periods mismatch between snapshot and extraction"
        )
    return snapshot
