import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v4
from value_analyser.recon.results import InputStatus, ReconOutcome
P=date(2024,3,31)
def obs(c,v,raw="numeric",reason=None):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="cash flow:",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type=raw,reason_code=reason)
def _bound_ext(periods, observations, warnings=()):
    # Gate D.1.6: derive snapshot evidence from the observations themselves.
    # The synthetic obs() helpers put every observation on row 1 with its own
    # raw label (concept), which no single label row can satisfy. Rebase each
    # observation onto a unique row (reusing a row only when the raw label
    # agrees), then group rows per block and build one label row per distinct
    # (row, raw label). Normalized labels use normalize_label (approved rules).
    periods = tuple(periods)
    period_to_column = tuple((i + 2, p) for i, p in enumerate(periods))
    rows_by_block = {}
    label_by_row = {}
    row_by_raw = {}
    rebased = []
    next_row = 1
    for o in observations:
        raw = o.source_label_raw
        if raw in row_by_raw:
            new_row = row_by_raw[raw]
        elif o.source_row in label_by_row:
            # same row, different raw label: allocate a fresh row so both
            # observations keep their own label evidence.
            new_row = next_row
            while new_row in label_by_row:
                new_row += 1
            next_row = new_row + 1
            row_by_raw[raw] = new_row
        else:
            new_row = o.source_row
            row_by_raw[raw] = new_row
            if new_row >= next_row:
                next_row = new_row + 1
        if new_row != o.source_row:
            o = replace(o, source_row=new_row,
                        source_coordinate=f"{o.source_coordinate[0]}{new_row}")
        rebased.append(o)
        rows_by_block.setdefault(o.block, set()).add(new_row)
        existing = label_by_row.get(new_row)
        if existing is not None and existing != raw:
            raise AssertionError(
                f"conflicting raw labels for synthetic row {new_row}: "
                f"{existing!r} vs {raw!r}")
        label_by_row[new_row] = raw
    boundaries = tuple(
        BlockBoundarySnapshot(
            heading_normalized=block, heading_row=1,
            rows=tuple(sorted(rows)), report_date_row=2,
            period_by_column=period_to_column)
        for block, rows in sorted(rows_by_block.items()))
    label_rows = tuple(
        LabelRowSnapshot(row=row, raw_label=raw,
                         normalized_label=normalize_label(raw),
                         heading_styled=False)
        for row, raw in sorted(label_by_row.items()))
    cap = _new_capability()
    snap = _mint_snapshot(
        workbook_sha256="0" * 64, sheet_name="Data Sheet", periods=periods,
        period_to_column=period_to_column, block_boundaries=boundaries,
        label_rows=label_rows, capability=cap)
    return WorkbookExtraction(
        workbook_path="x", workbook_sha256="0" * 64, sheet_name="Data Sheet",
        periods=periods, observations=tuple(rebased), warnings=warnings,
        blocks=(), snapshot=snap, _capability=cap)
    return WorkbookExtraction(workbook_path="x",workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),observations=tuple(observations),warnings=warnings,blocks=(),snapshot=snap,_capability=cap)
def ext(o): return _bound_ext((P,),o)
def make(ocf="100.00",inv="-30.00",fin="-20.00",net="50.00"): return ext([obs("Cash from Operating Activity",Decimal(ocf)),obs("Cash from Investing Activity",Decimal(inv)),obs("Cash from Financing Activity",Decimal(fin)),obs("Net Cash Flow",Decimal(net))])

def test_pass():
    r=run_v4(make(),P); assert r.outcome is ReconOutcome.PASS and r.diff==Decimal("0") and r.bound==Decimal("0.02") and r.k==4
def test_rounding_at_bound():
    r=run_v4(make(net="49.98"),P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("0.02")
def test_mismatch_beyond():
    r=run_v4(make(net="49.97"),P); assert r.outcome is ReconOutcome.MISMATCH and r.diff==Decimal("0.03")
def test_negative():
    r=run_v4(make(net="50.02"),P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("-0.02")
def test_missing_blank():
    e=ext([obs("Cash from Operating Activity",None,raw="blank"),obs("Cash from Investing Activity",Decimal("-30")),obs("Cash from Financing Activity",Decimal("-20")),obs("Net Cash Flow",Decimal("50"))])
    r=run_v4(e,P); assert r.outcome is ReconOutcome.NOT_EVALUABLE and r.inputs[0].status is InputStatus.PRESENT_MISSING
def test_type_error_preserves():
    e=ext([obs("Cash from Operating Activity",Decimal("100")),obs("Cash from Investing Activity",None,raw="text",reason="NON_NUMERIC_VALUE"),obs("Cash from Financing Activity",Decimal("-20")),obs("Net Cash Flow",Decimal("50"))])
    r=run_v4(e,P); assert r.reason_code=="NON_NUMERIC_VALUE"
