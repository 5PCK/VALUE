"""Annual Screener workbook reader for VALUE (Phase 3a, Task 2).

Implements the workbook-reading/extraction layer of
``docs/PHASE3A_AUTHORIZATION_ADDENDUM.md`` §3 against the frozen
MD-VALUE v1.2 dictionary. Scope is deliberately narrow:

- Reads ONLY the worksheet named ``Data Sheet``; presentation sheets
  are never read. Absent ``Data Sheet`` -> ``WORKSHEET_NOT_FOUND``.
- Values come from the XLSX ZIP/XML representation: the stored ``<v>``
  text is parsed with Task 1's strict ``parse_decimal``. openpyxl float
  values are never used as financial data (openpyxl is not used at all).
- Formulas are NEVER evaluated. A formula cell contributes its stored
  formula text plus its *cached* ``<v>`` only.
- The five cell states of addendum §3.3/§6 are distinguished exactly:
  1 blank, 2 formula-no-cache, 3 stored nonnumeric, 4 formula with
  nonnumeric cache, 5 valid numeric. Missing is never converted to 0,
  and nonnumeric content is never consumed numerically.
- Blocks are found by heading labels in column A (matched after §3.2
  normalisation), never by hard-coded rows/columns. The ``Quarters``
  block is skipped entirely.
- Annual periods come from the P&L ``Report Date`` row; BALANCE SHEET
  and CASH FLOW Report Date rows must match column-for-column.
  Non-31-March ends -> ``UNSUPPORTED_YEAR_END``; gaps, duplicates,
  out-of-order or cross-block mismatches -> ``PERIOD_STRUCTURE_MISMATCH``.
  Either failure rejects the whole dataset version (exception raised;
  nothing is returned).
- Label normalisation (§3.2): NFKC, whitespace runs (incl. NBSP)
  collapsed to one ASCII space and trimmed, casefold. Punctuation is
  significant. Matching is exact only; no fuzzy matching.
- The BALANCE SHEET ``Total`` pair follows approved decision U-B:
  first ``Total`` after ``Other Liabilities`` -> ``Total (liabilities
  side)``; second after ``Other Assets`` -> ``Total (assets side)``.
  Predecessors must be present in order, else both are ambiguous-missing.
- Duplicate normalised labels in a block (other than the Total pair)
  are ``DUPLICATE_LABEL``: neither occurrence is used.
- After extraction, duplicate ``(period_end, concept, "annual")`` keys
  (the dataset-version component is added by the later storage task)
  reject the whole extraction with ``DUPLICATE_RECORD`` (PDA-5C, §3.5),
  reporting key, values and source coordinates.

This module performs NO metric calculation, NO reconciliation, NO
storage, and NO basis/unit assertion (addendum §3.6/§3.7 belong to the
later import-orchestration task). It returns in-memory observations
with full §6 provenance fields.

Gate D (PDA-13): the same operation also retains an immutable
``ExtractionSnapshot`` (workbook hash, sheet, periods, period columns,
block boundaries, every column-A label row) bound to the returned
``WorkbookExtraction`` by a unique per-operation capability. The
snapshot is evidence retained for the future builder's provenance
validation; this module performs no Task 3 recomputation and no
ambiguity classification.
"""

from __future__ import annotations

import hashlib
import posixpath
import re
import unicodedata
import zipfile
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

from value_analyser.core.money import parse_decimal
from value_analyser.importer.labels import CANONICAL_CONCEPTS, canonical_concept as _labels_canonical_concept
from value_analyser.importer.snapshot import (
    BlockBoundarySnapshot,
    ExtractionSnapshot,
    LabelRowSnapshot,
    MetricInputError,
    validate_snapshot_provenance,
    _mint_snapshot,
    _new_capability,
)

__all__ = [
    "AMBIGUOUS_LABEL",
    "ANNUAL",
    "BLOCK_BALANCE_SHEET",
    "BLOCK_CASH_FLOW",
    "BLOCK_LABELS",
    "DUPLICATE_LABEL",
    "HEADING_NOT_FOUND",
    "MALFORMED_WORKBOOK",
    "PERIOD_STRUCTURE_MISMATCH",
    "UNSUPPORTED_YEAR_END",
    "UNSPECIFIED_STRUCTURE",
    "UNSUPPORTED_DATE_SYSTEM",
    "WORKSHEET_NOT_FOUND",
    "Block",
    "BlockBoundarySnapshot",
    "CANONICAL_CONCEPTS",
    "CellObservation",
    "DuplicateRecordDetail",
    "ExtractionSnapshot",
    "LabelRowSnapshot",
    "MetricInputError",
    "ReaderWarning",
    "WorkbookExtraction",
    "WorkbookReaderError",
    "extract_annual_workbook",
    "normalize_label",
    "validate_snapshot_provenance",
]

ANNUAL = "annual"

# Reader/dataset warning reason codes (addendum §3.3/§3.4, §6).
AMBIGUOUS_LABEL = "AMBIGUOUS_LABEL"
DUPLICATE_LABEL = "DUPLICATE_LABEL"
FORMULA_WITHOUT_CACHED_VALUE = "FORMULA_WITHOUT_CACHED_VALUE"
NON_NUMERIC_VALUE = "NON_NUMERIC_VALUE"

# Structural error codes (addendum §3.1/§3.5; raised, nothing returned).
WORKSHEET_NOT_FOUND = "WORKSHEET_NOT_FOUND"
HEADING_NOT_FOUND = "HEADING_NOT_FOUND"
UNSUPPORTED_YEAR_END = "UNSUPPORTED_YEAR_END"
PERIOD_STRUCTURE_MISMATCH = "PERIOD_STRUCTURE_MISMATCH"
UNSPECIFIED_STRUCTURE = "UNSPECIFIED_STRUCTURE"
DUPLICATE_RECORD = "DUPLICATE_RECORD"
MALFORMED_WORKBOOK = "MALFORMED_WORKBOOK"
UNSUPPORTED_DATE_SYSTEM = "UNSUPPORTED_DATE_SYSTEM"

# raw_cell_type values (addendum §6).
CELL_BLANK = "blank"
CELL_NUMERIC = "numeric"
CELL_TEXT = "text"
CELL_BOOLEAN = "boolean"
CELL_ERROR = "error"
CELL_FORMULA_NUMERIC = "formula-numeric-cache"
CELL_FORMULA_NONNUMERIC = "formula-nonnumeric-cache"
CELL_FORMULA_NO_CACHE = "formula-no-cache"

_NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_NS_PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"


def qn(tag: str) -> str:
    return f"{{{_NS_MAIN}}}{tag}"


# --------------------------------------------------------------------------
# Errors and result types
# --------------------------------------------------------------------------


class WorkbookReaderError(Exception):
    """Structural rejection of the whole dataset version.

    Carries a stable ``code`` (addendum §3.1/§3.5) plus human-readable
    ``detail`` including source coordinates where applicable. Raised
    instead of returning partial data: a rejected extraction yields no
    observations at all.
    """

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


@dataclass(frozen=True)
class CellObservation:
    """One annual observation with full §6 provenance.

    ``value`` is a ``Decimal`` only for state 5 (valid numeric); it is
    ``None`` for states 1-4. ``raw_cell_type`` + ``reason_code`` +
    ``source_formula`` distinguish those states; a TYPE_ERROR row
    (states 3-4, ``reason_code == NON_NUMERIC_VALUE``) is never
    rewritten as a blank. ``is_type_error`` derives from the reason.
    """

    period_end: date
    period_concept: str  # always ANNUAL in Phase 3a
    concept: str  # dictionary concept (alias-resolved where applicable)
    source_sheet: str
    source_row: int
    source_column: int  # 1-based column index (A=1); period alignment only
    source_coordinate: str  # e.g. "B17"
    source_label_raw: str  # label exactly as stored in the workbook
    source_label_normalized: str
    block: str  # normalised heading of the containing block
    value: Decimal | None
    raw_source_value: str | None  # lossless raw stored content; None iff blank/no-cache
    source_formula: str | None  # formula cell text as stored; None iff non-formula
    raw_cell_type: str
    reason_code: str | None

    @property
    def is_type_error(self) -> bool:
        return self.reason_code == NON_NUMERIC_VALUE

    @property
    def is_missing(self) -> bool:
        """Missing (blank or formula-no-cache), distinct from TYPE_ERROR."""
        return self.value is None and not self.is_type_error

    def dataset_key(self) -> tuple[date, str, str]:
        """PDA-5C key without the dataset-version component (storage adds it)."""
        return (self.period_end, self.concept, self.period_concept)


@dataclass(frozen=True)
class ReaderWarning:
    """A non-fatal dataset-level warning (addendum §3.4)."""

    reason_code: str
    detail: str
    block: str | None = None
    concept: str | None = None
    period_end: date | None = None
    source_coordinate: str | None = None


@dataclass(frozen=True)
class DuplicateRecordDetail:
    """One PDA-5C duplicate: key plus every colliding observation."""

    period_end: date
    concept: str
    period_concept: str
    observations: tuple[CellObservation, ...]


@dataclass
class Block:
    """A heading-delimited block of the Data Sheet."""

    heading_normalized: str
    heading_row: int
    rows: list[int] = field(default_factory=list)  # data rows (labels in col A)
    report_date_row: int | None = None
    period_by_column: dict[int, date] = field(default_factory=dict)


@dataclass(frozen=True)
class WorkbookExtraction:
    """In-memory result of a successful annual extraction (immutable).

    Carries its bound ``ExtractionSnapshot`` (Gate D, PDA-13): the
    snapshot and this extraction share the identical per-operation
    capability object, verified by identity in ``__post_init__``.
    Any binding/provenance failure raises ``MetricInputError`` with
    code ``PROVENANCE_MISMATCH`` — never a downgrade to missing data.
    """

    workbook_path: str
    workbook_sha256: str
    sheet_name: str
    periods: tuple[date, ...]  # validated consecutive 31-March ends, in order
    observations: tuple[CellObservation, ...]
    warnings: tuple[ReaderWarning, ...]
    blocks: tuple[str, ...]  # normalised headings encountered (incl. skipped)
    snapshot: ExtractionSnapshot  # bound evidence; required, no default
    _capability: object = field(default=None, compare=False, repr=False)

    def __post_init__(self) -> None:
        def fail(detail: str) -> MetricInputError:
            return MetricInputError("PROVENANCE_MISMATCH", detail)

        # 1. Capability present on the extraction itself.
        if self._capability is None:
            raise fail(
                "extraction carries no binding capability "
                "(snapshot pairing cannot be established)"
            )
        # 2. Snapshot type.
        if not isinstance(self.snapshot, ExtractionSnapshot):
            raise fail(
                f"snapshot must be an ExtractionSnapshot, "
                f"got {type(self.snapshot).__name__}"
            )
        snap = self.snapshot
        # 3. Capability IDENTITY (per-extraction pairing, not presence).
        if snap._capability is not self._capability:
            raise fail(
                "snapshot capability does not match extraction capability "
                "(snapshot was not minted for this extraction)"
            )
        # 4. Identity fields.
        if snap.workbook_sha256 != self.workbook_sha256:
            raise fail(
                f"workbook hash mismatch: snapshot {snap.workbook_sha256!r} "
                f"!= extraction {self.workbook_sha256!r}"
            )
        if snap.sheet_name != self.sheet_name:
            raise fail(
                f"sheet mismatch: snapshot {snap.sheet_name!r} "
                f"!= extraction {self.sheet_name!r}"
            )
        if snap.periods != self.periods:
            raise fail(
                f"periods mismatch: snapshot {snap.periods!r} "
                f"!= extraction {self.periods!r}"
            )
        # 5. Observation <-> snapshot consistency (one-directional:
        #    label rows/boundaries without observations are legitimate).
        column_period = dict(snap.period_to_column)
        label_by_row = {lr.row: lr for lr in snap.label_rows}
        rows_by_block = {b.heading_normalized: set(b.rows) for b in snap.block_boundaries}
        for obs in self.observations:
            where = (
                f"observation concept={obs.concept!r} "
                f"period={obs.period_end.isoformat()} at {obs.source_coordinate}"
            )
            if obs.source_sheet != snap.sheet_name:
                raise fail(
                    f"{where}: source_sheet {obs.source_sheet!r} "
                    f"!= snapshot sheet {snap.sheet_name!r}"
                )
            block_rows = rows_by_block.get(obs.block)
            if block_rows is None or obs.source_row not in block_rows:
                raise fail(
                    f"{where}: block {obs.block!r} row {obs.source_row} "
                    "not in snapshot block boundaries"
                )
            label_row = label_by_row.get(obs.source_row)
            if label_row is None or label_row.raw_label != obs.source_label_raw:
                raise fail(
                    f"{where}: source_label_raw {obs.source_label_raw!r} does "
                    f"not match snapshot label row {obs.source_row}"
                )
            if column_period.get(obs.source_column) != obs.period_end:
                raise fail(
                    f"{where}: source_column {obs.source_column} maps to "
                    f"{column_period.get(obs.source_column)!r} in snapshot, "
                    f"not {obs.period_end.isoformat()}"
                )

    def by_concept(self, concept: str) -> tuple[CellObservation, ...]:
        return tuple(o for o in self.observations if o.concept == concept)

    def get(self, concept: str, period_end: date) -> CellObservation:
        for obs in self.observations:
            if obs.concept == concept and obs.period_end == period_end:
                return obs
        raise KeyError(f"no observation for concept={concept!r} period={period_end}")


# --------------------------------------------------------------------------
# Label normalisation (addendum §3.2)
# --------------------------------------------------------------------------

_WHITESPACE_RUN = re.compile(r"\s+")
# Python's \s on str matches NBSP and other Unicode whitespace, which is
# exactly the §3.2 step-2 requirement.


def normalize_label(raw: str) -> str:
    """NFKC -> collapse whitespace runs to one ASCII space -> trim -> casefold.

    Punctuation is preserved (``&``, parentheses, colons kept), except
    that heading lookup applies the documented aliases separately.
    """
    normalized = unicodedata.normalize("NFKC", raw)
    normalized = _WHITESPACE_RUN.sub(" ", normalized)
    return normalized.strip().casefold()


# Heading detection uses the §3.2 alias set: "cash flow:" / "cash flow"
# both name the CASH FLOW: heading; "profit & loss" names PROFIT & LOSS.
_HEADING_ALIASES = {
    "profit & loss": "profit & loss",
    "balance sheet": "balance sheet",
    "cash flow:": "cash flow:",
    "cash flow": "cash flow:",
    "quarters": "quarters",
}

BLOCK_PROFIT_LOSS = "profit & loss"
BLOCK_BALANCE_SHEET = "balance sheet"
BLOCK_CASH_FLOW = "cash flow:"
BLOCK_QUARTERS = "quarters"
BLOCK_LABELS = (BLOCK_PROFIT_LOSS, BLOCK_BALANCE_SHEET, BLOCK_CASH_FLOW)

_TOTAL_NORMALIZED = "total"
_TOTAL_LIABILITIES = "Total (liabilities side)"
_TOTAL_ASSETS = "Total (assets side)"
_PREDECESSOR_LIABILITIES = "other liabilities"
_PREDECESSOR_ASSETS = "other assets"
_REPORT_DATE_NORMALIZED = "report date"
_DATA_SHEET_NAME = "Data Sheet"

# C1: approved canonical concept names (MD-VALUE v1.2 Screener labels),
# keyed by §3.2-normalised label. A row whose normalised label is in this
# registry is exposed under the canonical name (raw label kept in
# provenance); unregistered labels keep their stored label with outer
# whitespace trimmed. Matching remains exact after normalisation only.
#
# Gate D (PDA-13): labels.py is the SINGLE authoritative owner of the
# canonical registry; the reader consumes that one registry (imported
# above as CANONICAL_CONCEPTS) so reader/Task 3 divergence is impossible
# by construction rather than detected after the fact.


def canonical_concept(normalized_label: str, raw_label: str) -> str:
    """Canonical concept name for an exact normalised-label match (C1).

    Delegates to the single authoritative registry in labels.py.
    """
    return _labels_canonical_concept(normalized_label, raw_label)


# --------------------------------------------------------------------------
# Raw XLSX ZIP/XML layer (no openpyxl; <v> text is authoritative)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class _RawCell:
    """A cell exactly as stored in sheet XML."""

    row: int
    column: int
    coordinate: str
    cell_type_attr: str | None  # t attribute: s/str/inlineStr/b/e or None (number)
    value_text: str | None  # <v> text (shared-string index when t="s")
    formula_text: str | None  # <f> text, exactly as stored (None for shared <f .../>)
    has_formula: bool = False  # <f> element present, even if it has no text
    style_index: int | None = None  # s attribute (heading-style detection, C3)
    inline_text: str | None = None  # <is> text (t="inlineStr")


_CELL_REF_RE = re.compile(r"^([A-Z]+)([0-9]+)$")


def _column_index(letters: str) -> int:
    index = 0
    for ch in letters:
        index = index * 26 + (ord(ch) - ord("A") + 1)
    return index


def _malformed(detail: str, exc: BaseException | None = None) -> WorkbookReaderError:
    err = WorkbookReaderError(MALFORMED_WORKBOOK, detail)
    if exc is not None:
        err.__cause__ = exc
    return err


def _read_part(zf: zipfile.ZipFile, part: str) -> bytes:
    """Read a ZIP part, wrapping failures in WorkbookReaderError (C8)."""
    try:
        return zf.read(part)
    except KeyError as exc:
        raise _malformed(f"workbook is missing required part {part!r}", exc) from exc
    except (zipfile.BadZipFile, RuntimeError, OSError, EOFError, zipfile.LargeZipFile) as exc:
        raise _malformed(f"cannot read part {part!r} from workbook package: {exc}", exc) from exc


def _xml_from_bytes(data: bytes, part: str):
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise _malformed(f"part {part!r} is not well-formed XML: {exc}", exc) from exc


def _parse_sheet_path(zf: zipfile.ZipFile, sheet_name: str) -> str:
    """Resolve a worksheet name to its ZIP part via workbook.xml + rels."""
    workbook = _xml_from_bytes(_read_part(zf, "xl/workbook.xml"), "xl/workbook.xml")
    # C7: the 1904 date system shifts every serial; reject, never reinterpret.
    for pr in workbook.iter(qn("workbookPr")):
        if pr.get("date1904") in ("1", "true", "True"):
            raise WorkbookReaderError(
                UNSUPPORTED_DATE_SYSTEM,
                "workbook uses the 1904 date system (workbookPr date1904); "
                "only the 1900 system is supported, dates would be misread",
            )
    rels = _xml_from_bytes(_read_part(zf, "xl/_rels/workbook.xml.rels"), "xl/_rels/workbook.xml.rels")
    rel_targets = {
        rel.get("Id"): rel.get("Target")
        for rel in rels.findall(f"{{{_NS_PKG_REL}}}Relationship")
    }
    for sheet in workbook.iter(qn("sheet")):
        if sheet.get("name") == sheet_name:
            rid = sheet.get(f"{{{_NS_REL}}}id")
            target = rel_targets.get(rid) if rid else None
            if target:
                # C5: package-relative targets resolve against xl/;
                # normalise ../ and ./ (and a leading / as package-absolute).
                if target.startswith("/"):
                    part = posixpath.normpath(target.lstrip("/"))
                else:
                    part = posixpath.normpath(posixpath.join("xl", target))
                return part
    raise WorkbookReaderError(
        WORKSHEET_NOT_FOUND,
        f"worksheet {sheet_name!r} not found; available sheets are not read "
        "(presentation sheets are never used)",
    )


def _shared_strings(zf: zipfile.ZipFile) -> list[str]:
    try:
        data = zf.read("xl/sharedStrings.xml")
    except KeyError:
        return []
    except (zipfile.BadZipFile, RuntimeError, OSError, EOFError) as exc:
        raise _malformed(f"cannot read sharedStrings part: {exc}", exc) from exc
    root = _xml_from_bytes(data, "xl/sharedStrings.xml")
    strings: list[str] = []
    for si in root.findall(qn("si")):
        strings.append("".join(t.text or "" for t in si.iter(qn("t"))))
    return strings


def _bold_style_indexes(zf: zipfile.ZipFile) -> set[int]:
    """Style indexes whose font is bold (C3 heading detection). Empty if absent."""
    try:
        data = zf.read("xl/styles.xml")
    except KeyError:
        return set()
    except (zipfile.BadZipFile, RuntimeError, OSError, EOFError) as exc:
        raise _malformed(f"cannot read styles part: {exc}", exc) from exc
    root = _xml_from_bytes(data, "xl/styles.xml")
    fonts = root.find(qn("fonts"))
    xfs = root.find(qn("cellXfs"))
    if fonts is None or xfs is None:
        return set()
    bold = set()
    font_list = list(fonts.findall(qn("font")))
    for idx, xf in enumerate(xfs.findall(qn("xf"))):
        try:
            font_id = int(xf.get("fontId", "0"))
        except ValueError:
            continue
        if 0 <= font_id < len(font_list) and font_list[font_id].find(qn("b")) is not None:
            bold.add(idx)
    return bold


def _read_raw_cells(zf: zipfile.ZipFile, part: str) -> dict[tuple[int, int], _RawCell]:
    root = _xml_from_bytes(_read_part(zf, part), part)
    cells: dict[tuple[int, int], _RawCell] = {}
    sheet_data = root.find(qn("sheetData"))
    if sheet_data is None:
        return cells
    for row_el in sheet_data.findall(qn("row")):
        for c_el in row_el.findall(qn("c")):
            ref = c_el.get("r") or ""
            match = _CELL_REF_RE.match(ref)
            if match is None:
                continue
            column = _column_index(match.group(1))
            row = int(match.group(2))
            f_el = c_el.find(qn("f"))
            v_el = c_el.find(qn("v"))
            is_el = c_el.find(qn("is"))
            inline_text = None
            if is_el is not None:
                inline_text = "".join(t.text or "" for t in is_el.iter(qn("t")))
            if (row, column) in cells:
                raise _malformed(
                    f"duplicate cell coordinate {ref!r} in worksheet part {part!r}; "
                    "ambiguous workbook rejected, never silently overwritten"
                )
            style_index = None
            s_attr = c_el.get("s")
            if s_attr is not None:
                try:
                    style_index = int(s_attr)
                except ValueError:
                    style_index = None
            cells[(row, column)] = _RawCell(
                row=row,
                column=column,
                coordinate=ref,
                cell_type_attr=c_el.get("t"),
                value_text=v_el.text if v_el is not None else None,
                formula_text=f_el.text if f_el is not None else None,
                has_formula=f_el is not None,
                style_index=style_index,
                inline_text=inline_text,
            )
    return cells


def _cell_text(cell: _RawCell, shared: list[str]) -> str | None:
    """The text content of a cell (shared-string resolved), or None if none."""
    if cell.cell_type_attr == "s":
        if cell.value_text is None:
            return None
        try:
            idx = int(cell.value_text)
        except ValueError as exc:
            raise _malformed(
                f"cell {cell.coordinate} references invalid shared-string index "
                f"{cell.value_text!r}; malformed workbook, never treated as blank"
            ) from exc
        if idx < 0 or idx >= len(shared):
            exc = IndexError(
                f"shared-string index {idx} out of range for {len(shared)} strings"
            )
            raise _malformed(
                f"cell {cell.coordinate} references invalid shared-string index "
                f"{cell.value_text!r}; malformed workbook, never treated as blank"
            ) from exc
        return shared[idx]
    if cell.cell_type_attr == "inlineStr":
        return cell.inline_text
    return cell.value_text


# --------------------------------------------------------------------------
# Cell-state classification (addendum §3.3)
# --------------------------------------------------------------------------


def _classify_cell(
    cell: _RawCell | None, shared: list[str]
) -> tuple[Decimal | None, str | None, str, str | None, str | None]:
    """Return (value, raw_source_value, raw_cell_type, reason_code, formula).

    Implements §3.3 exactly. Numeric validity is decided by Task 1's
    strict ``parse_decimal`` on the stored ``<v>`` text; anything it
    rejects (text, boolean, error, or a numeric-looking string that is
    not in strict stored syntax) is nonnumeric. Formula cells are never
    evaluated; only their cached ``<v>`` is considered.
    """
    if cell is None:
        return None, None, CELL_BLANK, None, None

    formula = cell.formula_text if cell.has_formula else None
    text = _cell_text(cell, shared)
    t = cell.cell_type_attr

    def try_numeric(raw_text: str | None) -> Decimal | None:
        if raw_text is None:
            return None
        try:
            return parse_decimal(raw_text)
        except (TypeError, ValueError):
            return None

    if cell.has_formula:
        if text is None:
            # State 2: formula with no cached value.
            return None, None, CELL_FORMULA_NO_CACHE, FORMULA_WITHOUT_CACHED_VALUE, formula
        numeric = try_numeric(text) if t not in ("s", "str", "inlineStr", "b", "e") else None
        if numeric is not None:
            # State 5 (formula-numeric-cache). raw keeps the <v> text verbatim.
            return numeric, text, CELL_FORMULA_NUMERIC, None, formula
        # State 4: formula with nonnumeric cached result.
        return None, text, CELL_FORMULA_NONNUMERIC, NON_NUMERIC_VALUE, formula

    # Stored constant cell.
    if text is None:
        return None, None, CELL_BLANK, None, None
    if t == "b":
        return None, text, CELL_BOOLEAN, NON_NUMERIC_VALUE, None
    if t == "e":
        return None, text, CELL_ERROR, NON_NUMERIC_VALUE, None
    if t in ("s", "str", "inlineStr"):
        return None, text, CELL_TEXT, NON_NUMERIC_VALUE, None
    numeric = try_numeric(text)
    if numeric is not None:
        return numeric, text, CELL_NUMERIC, None, None
    # Numeric-typed cell whose <v> text is not strict numeric syntax:
    # nonnumeric content, never coerced (defensive; §3.3).
    return None, text, CELL_TEXT, NON_NUMERIC_VALUE, None


# --------------------------------------------------------------------------
# Period handling (addendum §3.1)
# --------------------------------------------------------------------------

_EXCEL_EPOCH = date(1899, 12, 30)


def _excel_serial_to_date(serial_text: str, coordinate: str) -> date:
    """Convert an Excel serial day count to a calendar date (1900 system).

    The stored ``<v>`` must be an integral serial; anything else in a
    Report Date cell is a structural defect. (The 1904 system is not
    used by Screener exports; workbookPr ``date1904`` handling is out
    of Phase 3a scope and absent here — verified False for the
    reference workbook.)
    """
    try:
        value = parse_decimal(serial_text)
    except (TypeError, ValueError) as exc:
        raise WorkbookReaderError(
            PERIOD_STRUCTURE_MISMATCH,
            f"Report Date cell {coordinate} holds non-numeric content "
            f"{serial_text!r}; cannot establish annual periods",
        ) from exc
    if value != value.to_integral_value():
        raise WorkbookReaderError(
            PERIOD_STRUCTURE_MISMATCH,
            f"Report Date cell {coordinate} serial {serial_text!r} is not "
            "an integral number of days",
        )
    return _EXCEL_EPOCH + timedelta(days=int(value))


def _validate_annual_periods(periods: list[date]) -> None:
    """Stages 1-2 of addendum §3.1, in order. Raises on any failure."""
    if not periods:
        raise WorkbookReaderError(
            PERIOD_STRUCTURE_MISMATCH,
            "P&L Report Date row contains no period columns",
        )
    # Stage 1 — year-end form: every end must be 31 March.
    for period in periods:
        if not (period.month == 3 and period.day == 31):
            raise WorkbookReaderError(
                UNSUPPORTED_YEAR_END,
                f"annual period-end {period.isoformat()} is not a 31 March year-end",
            )
    # Stage 2 — strictly consecutive, correctly ordered, no gaps/dups.
    for previous, current in zip(periods, periods[1:]):
        if (current - previous).days != 365 and not _is_consecutive_march(previous, current):
            raise WorkbookReaderError(
                PERIOD_STRUCTURE_MISMATCH,
                f"period sequence {previous.isoformat()} -> "
                f"{current.isoformat()} is gapped, duplicated or out of order",
            )
        if current <= previous:
            raise WorkbookReaderError(
                PERIOD_STRUCTURE_MISMATCH,
                f"period sequence {previous.isoformat()} -> "
                f"{current.isoformat()} is gapped, duplicated or out of order",
            )


def _is_consecutive_march(previous: date, current: date) -> bool:
    return current == date(previous.year + 1, 3, 31)


# --------------------------------------------------------------------------
# Main extraction
# --------------------------------------------------------------------------


def extract_annual_workbook(path: str | Path) -> WorkbookExtraction:
    """Extract validated annual observations from a Screener ``.xlsx``.

    Returns a ``WorkbookExtraction`` with every annual-block cell (one
    per period column per labelled concept row) as a ``CellObservation``
    carrying full provenance, plus dataset warnings for ambiguous /
    duplicate labels and nonnumeric / formula-no-cache cells.

    Raises ``WorkbookReaderError`` (nothing returned) for structural
    rejections: ``WORKSHEET_NOT_FOUND``, ``HEADING_NOT_FOUND``,
    ``UNSUPPORTED_YEAR_END``, ``PERIOD_STRUCTURE_MISMATCH``,
    ``DUPLICATE_RECORD``, or ``UNSPECIFIED_STRUCTURE`` for shapes the
    addendum does not cover (never guessed).
    """
    path = Path(path)
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise WorkbookReaderError(
            MALFORMED_WORKBOOK, f"{path}: cannot read workbook file: {exc}"
        ) from exc
    digest = hashlib.sha256(raw_bytes).hexdigest()
    warnings: list[ReaderWarning] = []

    try:
        zf = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise WorkbookReaderError(
            MALFORMED_WORKBOOK, f"{path}: not a readable .xlsx (ZIP) package: {exc}"
        ) from exc

    with zf:
        part = _parse_sheet_path(zf, _DATA_SHEET_NAME)
        shared = _shared_strings(zf)
        bold_styles = _bold_style_indexes(zf)
        cells = _read_raw_cells(zf, part)

    # --- Column-A labels (raw + normalised) for every row present. ---
    raw_label_by_row: dict[int, str] = {}
    for (row, col), cell in cells.items():
        if col == 1:
            text = _cell_text(cell, shared)
            if text is not None:
                raw_label_by_row[row] = text
    normalized_by_row = {r: normalize_label(t) for r, t in raw_label_by_row.items()}

    # --- Block discovery by heading labels in column A (§3.1, C3). ---
    # Known headings start financial blocks. Any other heading-styled
    # (bold) column-A label (e.g. META, PRICE:, DERIVED:) is an unknown
    # section boundary: it terminates the preceding block and is never
    # itself a financial block. 'Total' and 'Report Date' rows may also
    # carry bold styles in Screener exports and are data rows, not headings.
    def _is_unknown_heading(row: int) -> bool:
        norm = normalized_by_row[row]
        if norm in ("", _TOTAL_NORMALIZED, _REPORT_DATE_NORMALIZED):
            return False
        if norm in _HEADING_ALIASES:
            return False
        cell = cells.get((row, 1))
        return cell is not None and cell.style_index in bold_styles

    boundary_rows: list[tuple[int, str | None]] = []  # (row, canonical or None=unknown)
    for row in sorted(normalized_by_row):
        canonical = _HEADING_ALIASES.get(normalized_by_row[row])
        if canonical is not None:
            boundary_rows.append((row, canonical))
        elif _is_unknown_heading(row):
            boundary_rows.append((row, None))
    known_headings = [(r, c) for r, c in boundary_rows if c is not None]
    if not known_headings:
        raise WorkbookReaderError(
            HEADING_NOT_FOUND,
            "no PROFIT & LOSS / BALANCE SHEET / CASH FLOW: heading found "
            f"in column A of {_DATA_SHEET_NAME!r}",
        )

    blocks: dict[str, Block] = {}
    seen_headings: list[str] = []
    for idx, (heading_row, canonical) in enumerate(boundary_rows):
        if canonical is None:
            continue  # unknown section: terminates previous block, never a block
        end_row = boundary_rows[idx + 1][0] if idx + 1 < len(boundary_rows) else None
        data_rows = [
            r
            for r in sorted(normalized_by_row)
            if r > heading_row and (end_row is None or r < end_row)
        ]
        if canonical in blocks:
            raise WorkbookReaderError(
                UNSPECIFIED_STRUCTURE,
                f"heading {canonical!r} appears twice on {_DATA_SHEET_NAME!r} "
                f"at rows {blocks[canonical].heading_row} and {heading_row}; "
                "the addendum does not cover repeated heading blocks",
            )
        blocks[canonical] = Block(
            heading_normalized=canonical, heading_row=heading_row, rows=data_rows
        )
        seen_headings.append(canonical)

    for required in BLOCK_LABELS:
        if required not in blocks:
            raise WorkbookReaderError(
                HEADING_NOT_FOUND,
                f"required heading {required!r} not found in column A of "
                f"{_DATA_SHEET_NAME!r} (headings present: {seen_headings})",
            )

    # The Quarters block, if present, is skipped entirely (Option A);
    # its presence/absence never affects annual import.

    # --- Report Date rows + column alignment (§3.1). ---
    def report_date_map(block: Block) -> dict[int, date]:
        rd_rows = [r for r in block.rows if normalized_by_row[r] == _REPORT_DATE_NORMALIZED]
        if len(rd_rows) != 1:
            raise WorkbookReaderError(
                PERIOD_STRUCTURE_MISMATCH,
                f"block {block.heading_normalized!r} must contain exactly one "
                f"Report Date row, found {len(rd_rows)}",
            )
        block.report_date_row = rd_rows[0]
        result: dict[int, date] = {}
        for (row, col), cell in sorted(cells.items()):
            if row == rd_rows[0] and col > 1:
                text = _cell_text(cell, shared)
                if text is None or text.strip() == "":
                    continue
                result[col] = _excel_serial_to_date(text, cell.coordinate)
        return result

    pl_block = blocks[BLOCK_PROFIT_LOSS]
    pl_by_column = report_date_map(pl_block)
    pl_block.period_by_column = pl_by_column
    if not pl_by_column:
        raise WorkbookReaderError(
            PERIOD_STRUCTURE_MISMATCH,
            "P&L Report Date row contains no period columns",
        )
    ordered_columns = sorted(pl_by_column)
    periods = [pl_by_column[c] for c in ordered_columns]
    _validate_annual_periods(periods)

    for canonical in (BLOCK_BALANCE_SHEET, BLOCK_CASH_FLOW):
        other = blocks[canonical]
        other_by_column = report_date_map(other)
        other.period_by_column = other_by_column
        if other_by_column != pl_by_column:
            raise WorkbookReaderError(
                PERIOD_STRUCTURE_MISMATCH,
                f"{canonical!r} Report Date row does not match the P&L "
                "Report Date row column-for-column; columns are never shifted",
            )

    # --- Concept resolution per block (§3.2/§3.4, U-B Totals). ---
    # concept -> (row) for usable rows; ambiguous/duplicate rows warn
    # and yield no concept (dependents handle missing, per §3.4).
    observations: list[CellObservation] = []

    for canonical in BLOCK_LABELS:
        block = blocks[canonical]
        rows_by_normalized: dict[str, list[int]] = {}
        for r in block.rows:
            if r == block.report_date_row:
                continue
            if normalized_by_row[r] == "":
                continue
            rows_by_normalized.setdefault(normalized_by_row[r], []).append(r)

        concept_row: dict[str, int] = {}

        if canonical == BLOCK_BALANCE_SHEET:
            # U-B order-scoped Total aliases first.
            total_rows = rows_by_normalized.get(_TOTAL_NORMALIZED, [])
            resolved = _resolve_totals(block, total_rows, normalized_by_row, warnings)
            for concept, row in resolved.items():
                concept_row[concept] = row
                label_norm = _TOTAL_LIABILITIES.casefold() if concept == _TOTAL_LIABILITIES else _TOTAL_ASSETS.casefold()
                rows_by_normalized[label_norm] = [row]

        for label_norm, rows in rows_by_normalized.items():
            if label_norm in (_TOTAL_NORMALIZED,):
                continue  # handled above (BS) or ambiguous elsewhere (below)
            if label_norm.startswith("total ("):
                continue  # already resolved via U-B in BS block
            if len(rows) > 1:
                warnings.append(
                    ReaderWarning(
                        reason_code=DUPLICATE_LABEL,
                        detail=(
                            f"label {label_norm!r} appears {len(rows)} times in "
                            f"block {canonical!r} (rows {rows}); neither occurrence "
                            "is used"
                        ),
                        block=canonical,
                        concept=label_norm,
                    )
                )
                continue
            concept = canonical_concept(label_norm, raw_label_by_row[rows[0]])
            concept_row.setdefault(concept, rows[0])

        # Canonical concept naming: for non-Total labels the concept is
        # the raw stored label. (Dictionary concept names in MD-VALUE
        # v1.2 are exactly these Screener labels, e.g. "Sales",
        # "Net profit", "Cash from Operating Activity".)
        for concept, row in concept_row.items():
            raw_label = raw_label_by_row[row]
            label_norm = normalized_by_row[row]
            for col in ordered_columns:
                period = pl_by_column[col]
                cell = cells.get((row, col))
                value, raw_source, cell_type, reason, formula = _classify_cell(cell, shared)
                coordinate = cell.coordinate if cell else f"{_col_letter(col)}{row}"
                obs = CellObservation(
                    period_end=period,
                    period_concept=ANNUAL,
                    concept=concept,
                    source_sheet=_DATA_SHEET_NAME,
                    source_row=row,
                    source_column=col,
                    source_coordinate=coordinate,
                    source_label_raw=raw_label,
                    source_label_normalized=label_norm,
                    block=canonical,
                    value=value,
                    raw_source_value=raw_source,
                    source_formula=formula,
                    raw_cell_type=cell_type,
                    reason_code=reason,
                )
                observations.append(obs)
                if reason == NON_NUMERIC_VALUE:
                    warnings.append(
                        ReaderWarning(
                            reason_code=NON_NUMERIC_VALUE,
                            detail=(
                                f"non-numeric value {raw_source!r} at {coordinate} "
                                f"for concept {concept!r} period {period.isoformat()} "
                                "stored as TYPE_ERROR, never consumed numerically"
                            ),
                            block=canonical,
                            concept=concept,
                            period_end=period,
                            source_coordinate=coordinate,
                        )
                    )
                elif reason == FORMULA_WITHOUT_CACHED_VALUE:
                    warnings.append(
                        ReaderWarning(
                            reason_code=FORMULA_WITHOUT_CACHED_VALUE,
                            detail=(
                                f"formula at {coordinate} has no cached value for "
                                f"concept {concept!r} period {period.isoformat()}; "
                                "treated as missing, formula never evaluated"
                            ),
                            block=canonical,
                            concept=concept,
                            period_end=period,
                            source_coordinate=coordinate,
                        )
                    )

    # A bare "Total" label in P&L/CF blocks has no alias rule: ambiguous.
    for canonical in (BLOCK_PROFIT_LOSS, BLOCK_CASH_FLOW):
        block = blocks[canonical]
        for r in block.rows:
            if normalized_by_row[r] == _TOTAL_NORMALIZED:
                warnings.append(
                    ReaderWarning(
                        reason_code=AMBIGUOUS_LABEL,
                        detail=(
                            f"bare 'Total' label at row {r} in block {canonical!r} "
                            "has no order-scoped alias outside BALANCE SHEET; "
                            "treated as ambiguous-missing, never guessed"
                        ),
                        block=canonical,
                        concept=_TOTAL_NORMALIZED,
                    )
                )

    # --- PDA-5C duplicate-key rejection (§3.5). ---
    by_key: dict[tuple[date, str, str], list[CellObservation]] = {}
    for obs in observations:
        by_key.setdefault(obs.dataset_key(), []).append(obs)
    duplicates = [
        DuplicateRecordDetail(
            period_end=key[0],
            concept=key[1],
            period_concept=key[2],
            observations=tuple(group),
        )
        for key, group in sorted(by_key.items())
        if len(group) > 1
    ]
    if duplicates:
        rendered = "; ".join(
            f"key (period={d.period_end.isoformat()}, concept={d.concept!r}, "
            f"period_concept={d.period_concept!r}) from "
            + ", ".join(
                f"{o.source_coordinate}={o.value!r}" for o in d.observations
            )
            for d in duplicates
        )
        err = WorkbookReaderError(
            DUPLICATE_RECORD,
            f"duplicate (period_end, concept, period_concept) keys reject the "
            f"whole dataset version (PDA-5C); never merged/averaged/picked: {rendered}",
        )
        err.duplicates = tuple(duplicates)  # type: ignore[attr-defined]
        raise err

    # --- Gate D (PDA-13): retain the bound snapshot from this operation's
    # own locals (no re-extraction). Fresh capability per operation binds
    # exactly this snapshot to exactly this extraction. ---
    capability = _new_capability()
    snapshot = _mint_snapshot(
        workbook_sha256=digest,
        sheet_name=_DATA_SHEET_NAME,
        periods=tuple(periods),
        period_to_column=tuple(sorted(pl_by_column.items())),
        block_boundaries=tuple(
            BlockBoundarySnapshot(
                heading_normalized=canonical,
                heading_row=block.heading_row,
                rows=tuple(block.rows),
                report_date_row=block.report_date_row,
                period_by_column=tuple(sorted(block.period_by_column.items())),
            )
            for canonical, block in blocks.items()
        ),
        label_rows=tuple(
            LabelRowSnapshot(
                row=row,
                raw_label=raw_label_by_row[row],
                normalized_label=normalized_by_row[row],
                heading_styled=(
                    (row, 1) in cells
                    and cells[(row, 1)].style_index in bold_styles
                ),
            )
            for row in sorted(raw_label_by_row)
        ),
        capability=capability,
    )

    return WorkbookExtraction(
        workbook_path=str(path),
        workbook_sha256=digest,
        sheet_name=_DATA_SHEET_NAME,
        periods=tuple(periods),
        observations=tuple(observations),
        warnings=tuple(warnings),
        blocks=tuple(seen_headings),
        snapshot=snapshot,
        _capability=capability,
    )


def _resolve_totals(
    block: Block,
    total_rows: list[int],
    normalized_by_row: dict[int, str],
    warnings: list[ReaderWarning],
) -> dict[str, int]:
    """U-B: first Total after Other Liabilities / second after Other Assets.

    Both predecessor labels must be present, the first Total must follow
    Other Liabilities and the second Total must follow Other Assets, in
    that order. Otherwise both totals are ambiguous-missing.
    """
    resolved: dict[str, int] = {}
    if not total_rows:
        return resolved

    def rows_with(label: str) -> list[int]:
        return [r for r in block.rows if normalized_by_row[r] == label]

    liab_rows = rows_with(_PREDECESSOR_LIABILITIES)
    assets_rows = rows_with(_PREDECESSOR_ASSETS)
    other_liab = liab_rows[0] if len(liab_rows) == 1 else None
    other_assets = assets_rows[0] if len(assets_rows) == 1 else None
    ok = (
        len(total_rows) >= 2
        and len(liab_rows) == 1
        and len(assets_rows) == 1
        and other_liab is not None
        and other_assets is not None
        and total_rows[0] > other_liab
        and total_rows[1] > other_assets
        and other_liab < total_rows[0] < other_assets < total_rows[1]
    )
    if not ok:
        warnings.append(
            ReaderWarning(
                reason_code=AMBIGUOUS_LABEL,
                detail=(
                    "BALANCE SHEET 'Total' rows cannot be resolved by the "
                    "documented order (first Total after 'Other Liabilities', "
                    "second Total after 'Other Assets'); both treated as "
                    f"ambiguous-missing (total rows={total_rows}, "
                    f"other liabilities row={other_liab}, "
                    f"other assets row={other_assets})"
                ),
                block=BLOCK_BALANCE_SHEET,
                concept=_TOTAL_NORMALIZED,
            )
        )
        return resolved
    resolved[_TOTAL_LIABILITIES] = total_rows[0]
    resolved[_TOTAL_ASSETS] = total_rows[1]
    if len(total_rows) > 2:
        warnings.append(
            ReaderWarning(
                reason_code=DUPLICATE_LABEL,
                detail=(
                    f"BALANCE SHEET has {len(total_rows)} 'Total' rows; rows "
                    f"{total_rows[2:]} are unused (neither occurrence is used "
                    "beyond the documented pair is not permitted — extras ignored "
                    "with this warning)"
                ),
                block=BLOCK_BALANCE_SHEET,
                concept=_TOTAL_NORMALIZED,
            )
        )
        # Extras beyond the documented pair: be conservative and undo
        # resolution rather than partially guessing.
        warnings.append(
            ReaderWarning(
                reason_code=AMBIGUOUS_LABEL,
                detail=(
                    "more than two 'Total' rows in BALANCE SHEET; both totals "
                    "treated as ambiguous-missing rather than guessed"
                ),
                block=BLOCK_BALANCE_SHEET,
                concept=_TOTAL_NORMALIZED,
            )
        )
        return {}
    return resolved


def _col_letter(index: int) -> str:
    letters = ""
    while index > 0:
        index, rem = divmod(index - 1, 26)
        letters = chr(ord("A") + rem) + letters
    return letters
