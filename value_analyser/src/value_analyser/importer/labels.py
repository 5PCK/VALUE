"""Reusable label normalization, alias resolution, and block
identification for the VALUE annual importer (Phase 3a, Task 3).

Implements addendum §3.1/§3.2/§3.4 (MD-VALUE v1.2) as pure functions
over labelled rows, independent of XLSX parsing:

- §3.2 normalization: NFKC, whitespace runs (incl. NBSP) collapsed to
  one ASCII space, trimmed, casefolded. Punctuation is significant.
  Matching is exact after normalization only — no fuzzy, substring,
  or corrected-spelling matching.
- Canonical concept resolution: an exact normalized-label match to
  an approved concept yields the canonical name (raw label preserved
  by callers in provenance). Unregistered labels never satisfy an
  approved concept.
- Duplicates: a normalized label occurring more than once in a block
  resolves to nothing (``DUPLICATE_LABEL``); first/last is never
  silently picked.
- U-B Totals: first ``Total`` after a unique ``Other Liabilities``
  and second after a unique ``Other Assets``, in that order, become
  ``Total (liabilities side)`` / ``Total (assets side)``; any missing,
  duplicated, or out-of-order predecessor evidence leaves both
  unresolved (``AMBIGUOUS_LABEL``). Occurrence order alone never
  resolves a ``Total``.
- Blocks (§3.1): identified by column-A heading labels, never row
  numbers. ``Quarters`` is identified but marked skipped. Other
  heading-styled sections (e.g. META, PRICE:, DERIVED:) terminate
  the preceding block and are never financial blocks.
- ``Face value`` is block-scoped to BALANCE SHEET only.

This module performs no I/O, no metric calculation, and no storage.
It does not yet replace the logic inside ``workbook_reader`` (that
integration is a separately authorized task); the two implementations
must agree, and both are pinned by tests against the same reference
workbook.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping

__all__ = [
    "AMBIGUOUS_LABEL",
    "BLOCK_BALANCE_SHEET",
    "BLOCK_CASH_FLOW",
    "BLOCK_LABELS",
    "BLOCK_PROFIT_LOSS",
    "BLOCK_QUARTERS",
    "CANONICAL_CONCEPTS",
    "DUPLICATE_LABEL",
    "FACE_VALUE_BLOCK",
    "TOTAL_ASSETS_CONCEPT",
    "TOTAL_LIABILITIES_CONCEPT",
    "BlockIdentification",
    "BlockInfo",
    "LabelEntry",
    "LabelResolution",
    "LabelWarning",
    "canonical_concept",
    "identify_blocks",
    "normalize_label",
    "resolve_block_labels",
    "resolve_totals_ub",
]

# Warning reason codes (addendum §3.4/§6).
AMBIGUOUS_LABEL = "AMBIGUOUS_LABEL"
DUPLICATE_LABEL = "DUPLICATE_LABEL"

BLOCK_PROFIT_LOSS = "profit & loss"
BLOCK_BALANCE_SHEET = "balance sheet"
BLOCK_CASH_FLOW = "cash flow:"
BLOCK_QUARTERS = "quarters"
BLOCK_LABELS = (BLOCK_PROFIT_LOSS, BLOCK_BALANCE_SHEET, BLOCK_CASH_FLOW)

TOTAL_NORMALIZED = "total"
TOTAL_LIABILITIES_CONCEPT = "Total (liabilities side)"
TOTAL_ASSETS_CONCEPT = "Total (assets side)"
_PREDECESSOR_LIABILITIES = "other liabilities"
_PREDECESSOR_ASSETS = "other assets"
_REPORT_DATE_NORMALIZED = "report date"

FACE_VALUE_BLOCK = BLOCK_BALANCE_SHEET
_FACE_VALUE_NORMALIZED = "face value"

# Heading aliases (§3.2 alias set): "cash flow:" / "cash flow" both name
# the CASH FLOW: heading; "profit & loss" names PROFIT & LOSS.
_HEADING_ALIASES = {
    "profit & loss": BLOCK_PROFIT_LOSS,
    "balance sheet": BLOCK_BALANCE_SHEET,
    "cash flow:": BLOCK_CASH_FLOW,
    "cash flow": BLOCK_CASH_FLOW,
    "quarters": BLOCK_QUARTERS,
}

# Approved canonical concepts (MD-VALUE v1.2 Screener labels), keyed by
# exact §3.2-normalized label. Only these labels resolve to a canonical
# concept name; anything else is its own (trimmed) stored label and can
# never satisfy an approved concept.
#
# Gate D (PDA-13): this module is the SINGLE authoritative owner of the
# canonical registry. The workbook reader imports it from here (no
# second copy to drift). The public view is a read-only MappingProxyType
# over the private internal dict; internal code reads the dict directly.
_CANONICAL_CONCEPTS_INTERNAL: dict[str, str] = {}


def _register(name: str) -> None:
    _CANONICAL_CONCEPTS_INTERNAL[normalize_label(name)] = name


# --------------------------------------------------------------------------
# §3.2 normalization
# --------------------------------------------------------------------------

_WHITESPACE_RUN = re.compile(r"\s+")
# Python's \s on str matches NBSP and other Unicode whitespace, which is
# exactly the §3.2 step-2 requirement.


def normalize_label(raw: str) -> str:
    """NFKC -> collapse whitespace runs to one ASCII space -> trim -> casefold.

    Punctuation is preserved exactly. Matching after this function is
    exact only.
    """
    normalized = unicodedata.normalize("NFKC", raw)
    normalized = _WHITESPACE_RUN.sub(" ", normalized)
    return normalized.strip().casefold()


for _name in (
    "Sales", "Raw Material Cost", "Change in Inventory", "Power and Fuel",
    "Other Mfr. Exp", "Employee Cost", "Selling and admin", "Other Expenses",
    "Other Income", "Depreciation", "Interest", "Profit before tax", "Tax",
    "Net profit", "Dividend Amount", "Operating Profit", "Expenses",
    "Equity Share Capital", "Reserves", "Borrowings", "Other Liabilities",
    "Other Assets", "Net Block", "Capital Work in Progress", "Investments",
    "Receivables", "Inventory", "Cash & Bank", "No. of Equity Shares",
    "New Bonus Shares", "Face value",
    "Cash from Operating Activity", "Cash from Investing Activity",
    "Cash from Financing Activity", "Net Cash Flow",
):
    _register(_name)
del _name

CANONICAL_CONCEPTS: Mapping[str, str] = MappingProxyType(_CANONICAL_CONCEPTS_INTERNAL)


def canonical_concept(normalized_label: str, raw_label: str) -> str:
    """Canonical concept for an exact normalized match (C1/§3.2).

    Unregistered labels keep their stored text with whitespace runs
    collapsed to single spaces and outer whitespace trimmed; they do
    not become any approved concept.
    """
    if normalized_label in _CANONICAL_CONCEPTS_INTERNAL:
        return _CANONICAL_CONCEPTS_INTERNAL[normalized_label]
    return " ".join(raw_label.split())


# --------------------------------------------------------------------------
# Types
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class LabelWarning:
    reason_code: str
    detail: str
    block: str | None = None
    concept: str | None = None
    row: int | None = None


@dataclass(frozen=True)
class LabelEntry:
    """One labelled row: worksheet row number + raw column-A label."""

    row: int
    raw_label: str
    heading_styled: bool = False  # bold heading style (block boundary)


@dataclass
class BlockInfo:
    heading_normalized: str
    heading_row: int
    rows: list[int] = field(default_factory=list)  # data rows in this block
    skipped: bool = False  # True for Quarters (Option A: never imported)
    # True when this heading occurred more than once. The block is
    # retained in ``blocks`` for diagnosis but is ambiguous and must
    # never be consumed as an ordinary usable annual block.
    ambiguous: bool = False

    @property
    def is_usable_annual(self) -> bool:
        """Usable as an ordinary annual block (not skipped, not ambiguous)."""
        return not self.skipped and not self.ambiguous


@dataclass
class BlockIdentification:
    blocks: dict[str, BlockInfo]  # canonical heading -> info (incl. quarters)
    unknown_sections: tuple[tuple[int, str], ...] = ()  # (row, normalized)
    # Each repeated recognized heading, in row order:
    # (row, normalized heading, first occurrence row).
    duplicate_headings: tuple[tuple[int, str, int], ...] = ()
    warnings: tuple[LabelWarning, ...] = ()

    @property
    def missing_required(self) -> tuple[str, ...]:
        return tuple(h for h in BLOCK_LABELS if h not in self.blocks)

    @property
    def ambiguous_blocks(self) -> tuple[str, ...]:
        """Recognized headings whose block is ambiguous (heading repeated)."""
        return tuple(k for k, v in self.blocks.items() if v.ambiguous)

    @property
    def has_ambiguous_required(self) -> bool:
        return any(
            h in self.blocks and self.blocks[h].ambiguous for h in BLOCK_LABELS
        )

    def annual_blocks(self) -> dict[str, BlockInfo]:
        """Only ordinary usable annual blocks: excludes Quarters (skipped)
        and any ambiguous block. Ambiguous blocks remain inspectable via
        ``blocks``/``ambiguous_blocks`` for diagnosis."""
        return {k: v for k, v in self.blocks.items() if v.is_usable_annual}


@dataclass(frozen=True)
class LabelResolution:
    """Result of resolving one block's labels to concepts.

    ``concept_rows`` maps concept name -> worksheet row for every
    resolved concept. Ambiguous/duplicate labels appear only in
    ``warnings`` and never in ``concept_rows``.
    """

    block: str
    concept_rows: dict[str, int]
    warnings: tuple[LabelWarning, ...] = ()


# --------------------------------------------------------------------------
# §3.1 block identification
# --------------------------------------------------------------------------


def identify_blocks(entries: list[LabelEntry]) -> BlockIdentification:
    """Identify statement blocks by heading labels (§3.1).

    Known headings start a block; any other heading-styled label
    (``heading_styled=True``) is an unknown-section boundary that
    terminates the preceding block without starting a financial block.
    ``Total`` and ``Report Date`` rows are data rows even when boldly
    styled, never headings. Rows before the first heading belong to
    no block. ``Quarters`` is recorded with ``skipped=True``.

    A repeated recognized heading is reported explicitly in
    ``duplicate_headings`` (row, normalized heading, first row) with a
    ``DUPLICATE_LABEL`` warning; it still terminates the active
    section so following rows cannot leak into the earlier block, and
    neither occurrence is treated as an unambiguous block start.
    """
    blocks: dict[str, BlockInfo] = {}
    unknown: list[tuple[int, str]] = []
    duplicates: list[tuple[int, str, int]] = []
    warnings: list[LabelWarning] = []
    current: BlockInfo | None = None
    seen: dict[str, int] = {}

    for entry in sorted(entries, key=lambda e: e.row):
        norm = normalize_label(entry.raw_label)
        if norm == "":
            continue
        canonical = _HEADING_ALIASES.get(norm)
        if canonical is not None:
            if canonical in seen:
                # Repeated heading: report explicitly (never silently
                # pick first/last), mark the block ambiguous so it can
                # never be consumed as an ordinary usable annual block,
                # and still terminate the active section so following
                # rows cannot leak into a block.
                blocks[canonical].ambiguous = True
                duplicates.append((entry.row, canonical, seen[canonical]))
                warnings.append(
                    LabelWarning(
                        reason_code=DUPLICATE_LABEL,
                        detail=(
                            f"heading {canonical!r} repeated at row {entry.row} "
                            f"(first occurrence row {seen[canonical]}); block is "
                            "ambiguous, following rows are not appended to "
                            "the earlier block"
                        ),
                        block=canonical,
                        row=entry.row,
                    )
                )
                current = None
                continue
            seen[canonical] = entry.row
            current = BlockInfo(
                heading_normalized=canonical,
                heading_row=entry.row,
                skipped=(canonical == BLOCK_QUARTERS),
            )
            blocks[canonical] = current
            continue
        if (
            entry.heading_styled
            and norm not in (TOTAL_NORMALIZED, _REPORT_DATE_NORMALIZED)
        ):
            unknown.append((entry.row, norm))
            current = None
            continue
        if current is not None:
            current.rows.append(entry.row)
    return BlockIdentification(
        blocks=blocks,
        unknown_sections=tuple(unknown),
        duplicate_headings=tuple(duplicates),
        warnings=tuple(warnings),
    )


# --------------------------------------------------------------------------
# §3.2/§3.4 concept resolution + U-B Totals
# --------------------------------------------------------------------------


def resolve_totals_ub(
    entries_norm: list[tuple[int, str]],
    warnings: list[LabelWarning],
    block: str,
) -> dict[str, int]:
    """U-B: order-scoped Total aliases with exactly-one predecessors.

    ``entries_norm`` is ``(row, normalized_label)`` for the block's
    data rows. Returns concept -> row for resolved Totals; on any
    missing/duplicated/out-of-order predecessor evidence, returns {}
    and appends one ``AMBIGUOUS_LABEL`` warning. Never resolves by
    occurrence order alone.
    """
    total_rows = [r for r, n in entries_norm if n == TOTAL_NORMALIZED]
    if not total_rows:
        return {}
    liab_rows = [r for r, n in entries_norm if n == _PREDECESSOR_LIABILITIES]
    assets_rows = [r for r, n in entries_norm if n == _PREDECESSOR_ASSETS]
    ok = (
        len(total_rows) >= 2
        and len(liab_rows) == 1
        and len(assets_rows) == 1
        and liab_rows[0] < total_rows[0] < assets_rows[0] < total_rows[1]
    )
    if not ok:
        warnings.append(
            LabelWarning(
                reason_code=AMBIGUOUS_LABEL,
                detail=(
                    "BALANCE SHEET 'Total' rows cannot be resolved: require "
                    "exactly one 'Other Liabilities' before the first 'Total' "
                    "and exactly one 'Other Assets' before the second 'Total', "
                    "in that order; both left ambiguous-missing"
                ),
                block=block,
                concept=TOTAL_NORMALIZED,
            )
        )
        return {}
    resolved = {
        TOTAL_LIABILITIES_CONCEPT: total_rows[0],
        TOTAL_ASSETS_CONCEPT: total_rows[1],
    }
    if len(total_rows) > 2:
        warnings.append(
            LabelWarning(
                reason_code=DUPLICATE_LABEL,
                detail=f"extra 'Total' rows {total_rows[2:]} are unused",
                block=block,
                concept=TOTAL_NORMALIZED,
            )
        )
    return resolved


def resolve_block_labels(
    block: str, entries: list[LabelEntry]
) -> LabelResolution:
    """Resolve one block's data-row labels to concepts (§3.2/§3.4, U-B).

    Duplicate normalized labels resolve to nothing. A bare ``Total``
    outside BALANCE SHEET is ambiguous-missing. ``Face value`` only
    resolves inside BALANCE SHEET. Report Date rows are not concepts.
    """
    warnings: list[LabelWarning] = []
    data = [
        (e.row, e.raw_label, normalize_label(e.raw_label))
        for e in sorted(entries, key=lambda x: x.row)
    ]
    data = [(r, raw, n) for r, raw, n in data if n not in ("", _REPORT_DATE_NORMALIZED)]

    by_norm: dict[str, list[tuple[int, str]]] = {}
    for row, raw, norm in data:
        by_norm.setdefault(norm, []).append((row, raw))

    concept_rows: dict[str, int] = {}

    if block == BLOCK_BALANCE_SHEET:
        concept_rows.update(
            resolve_totals_ub([(r, n) for r, _, n in data], warnings, block)
        )

    for norm, occurrences in by_norm.items():
        if norm == TOTAL_NORMALIZED:
            if block != BLOCK_BALANCE_SHEET:
                for row, _ in occurrences:
                    warnings.append(
                        LabelWarning(
                            reason_code=AMBIGUOUS_LABEL,
                            detail=(
                                f"bare 'Total' at row {row} in block {block!r} "
                                "has no order-scoped alias outside BALANCE "
                                "SHEET; treated as ambiguous-missing"
                            ),
                            block=block,
                            concept=TOTAL_NORMALIZED,
                            row=row,
                        )
                    )
            continue  # BS handles Total via U-B above
        if norm.startswith("total ("):
            continue  # alias-resolved names are outputs, never inputs
        if len(occurrences) > 1:
            warnings.append(
                LabelWarning(
                    reason_code=DUPLICATE_LABEL,
                    detail=(
                        f"label {norm!r} appears {len(occurrences)} times in "
                        f"block {block!r} (rows {[r for r, _ in occurrences]}); "
                        "neither occurrence is used"
                    ),
                    block=block,
                    concept=norm,
                    row=occurrences[0][0],
                )
            )
            continue
        row, raw = occurrences[0]
        if norm == _FACE_VALUE_NORMALIZED and block != FACE_VALUE_BLOCK:
            warnings.append(
                LabelWarning(
                    reason_code=AMBIGUOUS_LABEL,
                    detail=(
                        f"'Face value' at row {row} is outside BALANCE SHEET; "
                        f"block-scoped label never satisfies the BALANCE "
                        "SHEET concept from another block"
                    ),
                    block=block,
                    concept=norm,
                    row=row,
                )
            )
            continue
        concept_rows.setdefault(canonical_concept(norm, raw), row)

    return LabelResolution(
        block=block, concept_rows=concept_rows, warnings=tuple(warnings)
    )
