import pytest
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v2
from value_analyser.recon.results import InputStatus, ReconOutcome
P=date(2024,3,31)
def obs(c,v,raw="numeric",reason=None):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="profit & loss",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type=raw,reason_code=reason)
def _bound_ext(periods,observations,warnings=()):
    cap=_new_capability(); snap=_mint_snapshot(workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),period_to_column=tuple((i+2,p) for i,p in enumerate(periods)),block_boundaries=(),label_rows=(),capability=cap)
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
