import pytest
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v4
from value_analyser.recon.results import InputStatus, ReconOutcome
P=date(2024,3,31)
def obs(c,v,raw="numeric",reason=None):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="cash flow:",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type=raw,reason_code=reason)
def _bound_ext(periods,observations,warnings=()):
    cap=_new_capability(); snap=_mint_snapshot(workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),period_to_column=tuple((i+2,p) for i,p in enumerate(periods)),block_boundaries=(),label_rows=(),capability=cap)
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
