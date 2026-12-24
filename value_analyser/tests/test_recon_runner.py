import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction, extract_annual_workbook
from value_analyser.recon import run_all_reconciliations
from value_analyser.recon.results import ReconOutcome, V3Aggregate
from value_analyser.recon.runner import Order

P=date(2024,3,31); P2=date(2023,3,31)
def obs(c,v,period=P,block="profit & loss"):
    return CellObservation(period_end=period,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block=block,value=Decimal(v) if v is not None else None,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type="numeric" if v is not None else "blank",reason_code=None)
def all_obs(period):
    return [
        obs("Sales","190",period),obs("Raw Material Cost","100",period),obs("Change in Inventory","10",period),obs("Power and Fuel","5",period),
        obs("Other Mfr. Exp","5",period),obs("Employee Cost","0",period),obs("Selling and admin","0",period),obs("Other Expenses","0",period),
        obs("Other Income","10",period),obs("Depreciation","5",period),obs("Interest","3",period),obs("Profit before tax","102",period),obs("Tax","20",period),obs("Net profit","82",period),
        obs("Equity Share Capital","5",period,"balance sheet"),obs("Reserves","150",period,"balance sheet"),obs("Borrowings","80",period,"balance sheet"),obs("Other Liabilities","20",period,"balance sheet"),
        obs("Total (liabilities side)","255",period,"balance sheet"),obs("Net Block","100",period,"balance sheet"),obs("Capital Work in Progress","50",period,"balance sheet"),
        obs("Investments","50",period,"balance sheet"),obs("Other Assets","55",period,"balance sheet"),obs("Total (assets side)","255",period,"balance sheet"),
        obs("No. of Equity Shares","10000000",period,"balance sheet"),obs("Face value","5",period,"balance sheet"),
        obs("Cash from Operating Activity","100",period,"cash flow:"),obs("Cash from Investing Activity","-30",period,"cash flow:"),obs("Cash from Financing Activity","-20",period,"cash flow:"),obs("Net Cash Flow","50",period,"cash flow:"),
    ]
def _bound_ext(periods, observations, warnings=()):
    # Gate D.1.6: derive snapshot evidence from the observations themselves.
    # The synthetic obs() helpers put every observation on row 1 with its own
    # raw label (concept), which no single label row can satisfy. Rebase each
    # observation onto a unique row (reusing a row only when the raw label
    # agrees), then group rows per block and build one label row per distinct
    # (row, raw label). Normalized labels use normalize_label (approved rules).
    periods = tuple(periods)
    period_to_column = tuple((i + 2, p) for i, p in enumerate(periods))
    # Gate D.1.10: every observation's column must map (in the snapshot) to
    # its own period_end. Derive each column from period_to_column; fail
    # loudly if an observation's period is absent from the mapping.
    column_by_period = {p: column for column, p in period_to_column}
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
        if o.period_end not in column_by_period:
            raise AssertionError(
                f"observation period {o.period_end!r} has no column in "
                f"period_to_column {period_to_column!r}")
        new_column = column_by_period[o.period_end]
        if new_row != o.source_row or new_column != o.source_column:
            o = replace(o, source_row=new_row, source_column=new_column,
                        source_coordinate=f"{chr(64 + new_column)}{new_row}")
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
def ext(periods):
    o=[]
    for p in periods: o+=all_obs(p)
    return _bound_ext(periods,o)

def test_order_and_count():
    r=run_all_reconciliations(ext([P]))
    ids=[getattr(x,"check_id","V3") for x in r]
    assert ids==list(Order) and len(r)==8
    assert isinstance(r[6],V3Aggregate)

def test_periods_ascending_regardless_of_input_order():
    r=run_all_reconciliations(ext([P,P2]))
    periods=[x.period_end for x in r]
    assert periods==sorted(periods) and periods[0]==P2

def test_duplicate_key_raises():
    e=ext([P]); o=list(e.observations)+[all_obs(P)[0]]
    e2=_bound_ext((P,),o)
    with pytest.raises(ValueError): run_all_reconciliations(e2)

def test_v3_aggregate_identity_is_runner_objects():
    r = run_all_reconciliations(ext([P]))
    agg = r[6]
    assert isinstance(agg, V3Aggregate)
    assert agg.components[0] is r[3]  # V3a exact object
    assert agg.components[1] is r[4]  # V3b exact object
    assert agg.components[2] is r[5]  # V3c exact object

def test_v3_aggregate_identity_each_period():
    r = run_all_reconciliations(ext([P, P2]))
    for base in (0, 8):
        agg = r[base + 6]
        assert agg.components[0] is r[base + 3]
        assert agg.components[1] is r[base + 4]
        assert agg.components[2] is r[base + 5]

def test_check_independence_not_evaluable_does_not_short_circuit():
    e=ext([P]); o=[x for x in e.observations if x.concept!="Tax"]
    e2=_bound_ext((P,),o)
    r=run_all_reconciliations(e2)
    assert r[2].outcome is ReconOutcome.NOT_EVALUABLE  # V2
    assert r[0].outcome is ReconOutcome.PASS and r[7].outcome is ReconOutcome.PASS

REPO=Path(__file__).resolve().parents[2]
REAL_WORKBOOK=REPO/"uploads"/"Natl. Aluminium.xlsx"
@pytest.mark.skipif(not REAL_WORKBOOK.exists(), reason="reference workbook not present")
def test_real_workbook():
    e=extract_annual_workbook(REAL_WORKBOOK)
    r=run_all_reconciliations(e)
    assert len(r)==80
    for x in r:
        cid=getattr(x,"check_id","V3")
        if cid=="V5":
            assert x.outcome is ReconOutcome.ROUNDING
            assert abs(x.diff) <= Decimal("50000")
        elif cid=="V3":
            assert x.outcome is ReconOutcome.PASS
        else:
            assert x.outcome is ReconOutcome.PASS and x.diff==Decimal("0")
    v5={x.period_end:x.diff for x in r if getattr(x,"check_id",None)=="V5"}
    assert v5[date(2017,3,31)]==Decimal("44420") and v5[date(2018,3,31)]==Decimal("44420")
    assert v5[date(2019,3,31)]==Decimal("-12510") and v5[date(2020,3,31)]==Decimal("-12510")
    for y in range(2021,2027): assert v5[date(y,3,31)]==Decimal("-41065")
