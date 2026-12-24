import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal, getcontext
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v2, run_v5
from value_analyser.recon.results import ReconOutcome

P=date(2024,3,31)
def obs(c,v):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="profit & loss",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type="numeric",reason_code=None)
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

@pytest.mark.parametrize("prec",[1,6,28,50])
def test_ambient_prec_no_effect(prec):
    big="123456789012345678901234567890123456789.01"
    e=ext([obs("Profit before tax",Decimal(big)),obs("Tax",Decimal("0.01")),obs("Net profit",Decimal("123456789012345678901234567890123456789.00"))])
    old=getcontext().prec
    try:
        getcontext().prec=prec
        r=run_v2(e,P)
        assert r.outcome is ReconOutcome.PASS and r.diff==Decimal("0")
    finally:
        getcontext().prec=old

@pytest.mark.parametrize("prec",[1,6,28,50])
def test_ambient_prec_rounding_unchanged(prec):
    e=ext([obs("Profit before tax",Decimal("100.00")),obs("Tax",Decimal("20.00")),obs("Net profit",Decimal("79.99"))])
    old=getcontext().prec
    try:
        getcontext().prec=prec
        r=run_v2(e,P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("0.01") and r.bound==Decimal("0.015")
    finally: getcontext().prec=old

def test_cancellation_exact():
    # (a - b) where a,b share huge common part: 1e40 + 0.01 - 1e40 = notice
    a=Decimal("1"+"0"*40+".01"); b=Decimal("1"+"0"*40)
    e=ext([obs("Profit before tax",a),obs("Tax",b),obs("Net profit",Decimal("0.00"))])
    r=run_v2(e,P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("0.01")

def test_tiny_values():
    e=ext([obs("Profit before tax",Decimal("0.000000000000000001")),obs("Tax",Decimal("0")),obs("Net profit",Decimal("0"))])
    r=run_v2(e,P); assert r.diff==Decimal("0.000000000000000001") and r.outcome is ReconOutcome.ROUNDING

def test_scientific_notation_values():
    e=ext([obs("Profit before tax",Decimal("1E+2")),obs("Tax",Decimal("2E+1")),obs("Net profit",Decimal("8E+1"))])
    r=run_v2(e,P); assert r.outcome is ReconOutcome.PASS and r.diff==Decimal("0")

def test_v5_large_exact():
    e=ext([obs("No. of Equity Shares",Decimal("123456789012345678")),obs("Face value",Decimal("5")),obs("Equity Share Capital",Decimal("61728394506.172839"))])
    # capital*1e7 = 617283945061728390 ; shares*5=617283945061728390
    # capital value: 61728394506.172839 *1e7 = 617283945061728390 exact?
    r=run_v5(e,P); assert r.diff==Decimal("0") and r.outcome is ReconOutcome.PASS

def test_negative_zero_is_real_zero():
    e=ext([obs("Profit before tax",Decimal("-0.00")),obs("Tax",Decimal("0.00")),obs("Net profit",Decimal("0.00"))])
    r=run_v2(e,P); assert r.outcome is ReconOutcome.PASS and r.diff==Decimal("0")

def test_non_decimal_rejected():
    e=ext([obs("Profit before tax",100),obs("Tax",Decimal("20")),obs("Net profit",Decimal("80"))])  # type: ignore
    with pytest.raises(TypeError): run_v2(e,P)

def test_float_rejected():
    e=ext([obs("Profit before tax",100.0),obs("Tax",Decimal("20")),obs("Net profit",Decimal("80"))])  # type: ignore
    with pytest.raises(TypeError): run_v2(e,P)

def test_nonfinite_rejected():
    e=ext([obs("Profit before tax",Decimal("Infinity")),obs("Tax",Decimal("20")),obs("Net profit",Decimal("80"))])
    with pytest.raises(ValueError): run_v2(e,P)

def test_context_not_mutated():
    before=getcontext().prec
    e=ext([obs("Profit before tax",Decimal("100")),obs("Tax",Decimal("20")),obs("Net profit",Decimal("80"))])
    run_v2(e,P); assert getcontext().prec==before
