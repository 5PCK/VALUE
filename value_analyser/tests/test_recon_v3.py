import pytest
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v3, run_v3a, run_v3b, run_v3c
from value_analyser.recon.results import InputStatus, ReconOutcome, V3Aggregate
P=date(2024,3,31)
def obs(c,v,raw="numeric",reason=None,block="balance sheet"):
    return CellObservation(period_end=P,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block=block,value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type=raw,reason_code=reason)
def _bound_ext(periods,observations,warnings=()):
    cap=_new_capability(); snap=_mint_snapshot(workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),period_to_column=tuple((i+2,p) for i,p in enumerate(periods)),block_boundaries=(),label_rows=(),capability=cap)
    return WorkbookExtraction(workbook_path="x",workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),observations=tuple(observations),warnings=warnings,blocks=(),snapshot=snap,_capability=cap)
def ext(o,warnings=()): return _bound_ext((P,),o,warnings)
def bs(total_liab="300.00", total_assets="300.00", net_block="100.00"):
    # liab: 50+150+80+20=300 ; assets: net_block+50+50+100
    other_assets = Decimal(total_assets)-Decimal(net_block)-Decimal("100")
    return ext([obs("Equity Share Capital",Decimal("50")),obs("Reserves",Decimal("150")),obs("Borrowings",Decimal("80")),obs("Other Liabilities",Decimal("20")),
                obs("Total (liabilities side)",Decimal(total_liab)),obs("Net Block",Decimal(net_block)),obs("Capital Work in Progress",Decimal("50")),
                obs("Investments",Decimal("50")),obs("Other Assets",other_assets),obs("Total (assets side)",Decimal(total_assets))])

def test_v3a_pass():
    r=run_v3a(bs(),P); assert r.outcome is ReconOutcome.PASS and r.diff==Decimal("0") and r.bound==Decimal("0.025") and r.k==5 and len(r.inputs)==5
def test_v3a_rounding_002():
    r=run_v3a(bs(total_liab="299.98"),P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("0.02")
def test_v3a_mismatch_003():
    r=run_v3a(bs(total_liab="299.97"),P); assert r.outcome is ReconOutcome.MISMATCH and r.diff==Decimal("0.03")
def test_v3b_boundaries():
    # Perturb only the Total row (components unchanged): diff 0.02 ROUNDING, 0.03 MISMATCH
    e=bs(); o=[obs("Total (assets side)",Decimal("299.98")) if x.concept=="Total (assets side)" else x for x in e.observations]
    assert run_v3b(ext(o),P).outcome is ReconOutcome.ROUNDING
    o2=[obs("Total (assets side)",Decimal("299.97")) if x.concept=="Total (assets side)" else x for x in e.observations]
    assert run_v3b(ext(o2),P).outcome is ReconOutcome.MISMATCH
def test_v3c_boundaries():
    r=run_v3c(bs(total_liab="300.01"),P); assert r.outcome is ReconOutcome.ROUNDING and r.diff==Decimal("0.01") and r.bound==Decimal("0.01") and r.k==2
    r2=run_v3c(bs(total_liab="300.02"),P); assert r2.outcome is ReconOutcome.MISMATCH and r2.diff==Decimal("0.02")
def test_v3_aggregate_pass_and_no_numeric_fields():
    a=run_v3(bs(),P); assert isinstance(a,V3Aggregate) and a.outcome is ReconOutcome.PASS and [c.check_id for c in a.components]==["V3a","V3b","V3c"]
    assert not hasattr(a,"diff") and not hasattr(a,"bound")
def test_v3_aggregate_worst_of():
    # V3a mismatch (0.03), others pass-ish: make liab mismatch but totals equal? V3c needs liab==assets; choose liab 299.97 assets 299.97? then V3b diff...
    # Simpler: V3a rounding, V3b pass, V3c rounding -> aggregate ROUNDING
    a=run_v3(bs(total_liab="299.98", total_assets="300.00"),P)
    # V3a ROUNDING, V3b PASS, V3c (299.98-300)=-0.02 MISMATCH -> aggregate MISMATCH
    assert a.outcome is ReconOutcome.MISMATCH
def test_v3_aggregate_not_evaluable_beats_rounding():
    # Fixture with BOTH outcomes present: V3a NOT_EVALUABLE (Reserves absent),
    # V3b PASS, V3c ROUNDING (Total liab 300.00 - Total assets 299.99 = 0.01).
    # Assets components sum to 300.00, so V3b diff = +0.01 ROUNDING too; adjust
    # Other Assets so V3b is PASS while V3c stays ROUNDING: components=299.99.
    e=bs(total_assets="299.99")
    o=[x for x in e.observations if x.concept!="Reserves"]
    # Total(liab)=300.00, Total(assets)=299.99 -> V3c ROUNDING; V3b components sum 299.99 -> PASS
    a=run_v3(ext(o),P)
    assert a.components[0].outcome is ReconOutcome.NOT_EVALUABLE
    assert a.components[1].outcome is ReconOutcome.PASS
    assert a.components[2].outcome is ReconOutcome.ROUNDING
    assert a.outcome is ReconOutcome.NOT_EVALUABLE
def test_v3a_missing_total_concept_not_found():
    e=bs(); o=[x for x in e.observations if x.concept!="Total (liabilities side)"]
    r=run_v3a(ext(o),P); assert r.inputs[-1].status is InputStatus.CONCEPT_NOT_FOUND and r.inputs[-1].observation is None
def test_v3aggregate_constructor_validation():
    a=run_v3(bs(),P)
    with pytest.raises(ValueError):
        V3Aggregate(period_end=P,period_concept="annual",outcome=ReconOutcome.PASS,components=(a.components[1],a.components[0],a.components[2]))
    with pytest.raises(ValueError):
        V3Aggregate(period_end=P,period_concept="annual",outcome=ReconOutcome.MISMATCH,components=a.components)
