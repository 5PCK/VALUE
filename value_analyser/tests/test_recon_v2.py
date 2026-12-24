import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v2
from value_analyser.recon.results import InputStatus, ReconOutcome
P=date(2024,3,31)
def obs(c,v,raw="numeric",reason=None):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="profit & loss",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type=raw,reason_code=reason)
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
def make(pbt="100.00",tax="20.00",net="80.00"): return ext([obs("Profit before tax",Decimal(pbt)),obs("Tax",Decimal(tax)),obs("Net profit",Decimal(net))])

def test_pass():
    r=run_v2(make(),P); assert r.outcome is ReconOutcome.PASS and r.diff==Decimal("0") and r.bound==Decimal("0.015") and r.k==3
def test_rounding_001():
    r=run_v2(make(net="79.99"),P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("0.01")
def test_mismatch_002():
    r=run_v2(make(net="79.98"),P); assert r.outcome is ReconOutcome.MISMATCH and r.diff==Decimal("0.02") and r.reason_code=="RECONCILIATION_MISMATCH"
def test_negative_rounding():
    r=run_v2(make(net="80.01"),P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("-0.01")
def test_missing_tax():
    e=ext([obs("Profit before tax",Decimal("100")),obs("Tax",None,raw="blank"),obs("Net profit",Decimal("80"))])
    r=run_v2(e,P); assert r.outcome is ReconOutcome.NOT_EVALUABLE and r.inputs[1].status is InputStatus.PRESENT_MISSING and r.reason_code=="MISSING_INPUT"
def test_real_zero_is_numeric_not_missing():
    r=run_v2(make(pbt="0.00",tax="0.00",net="0.00"),P); assert r.outcome is ReconOutcome.PASS and all(i.status is InputStatus.PRESENT_NUMERIC for i in r.inputs)
def test_absent_net_profit():
    e=ext([obs("Profit before tax",Decimal("100")),obs("Tax",Decimal("20"))])
    r=run_v2(e,P); assert r.inputs[2].status is InputStatus.CONCEPT_NOT_FOUND and r.outcome is ReconOutcome.NOT_EVALUABLE
