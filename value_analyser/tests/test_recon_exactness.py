import pytest
from datetime import date
from decimal import Decimal, getcontext
from value_analyser.importer.snapshot import _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v2, run_v5
from value_analyser.recon.results import ReconOutcome

P=date(2024,3,31)
def obs(c,v):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="profit & loss",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type="numeric",reason_code=None)
def _bound_ext(periods,observations,warnings=()):
    cap=_new_capability(); snap=_mint_snapshot(workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),period_to_column=tuple((i+2,p) for i,p in enumerate(periods)),block_boundaries=(),label_rows=(),capability=cap)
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
