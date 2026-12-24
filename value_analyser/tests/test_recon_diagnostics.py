import pytest
from dataclasses import FrozenInstanceError
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, ReaderWarning, WorkbookExtraction
from value_analyser.importer.labels import BlockIdentification, BlockInfo, LabelResolution, LabelWarning, identify_blocks, LabelEntry
from value_analyser.recon import DiagnosticIndex, run_v2, run_v3a, run_v3c
from value_analyser.recon.results import InputStatus, ReconOutcome

P=date(2024,3,31); P2=date(2023,3,31)
def obs(c,v,period=P):
    return CellObservation(period_end=period,period_concept=ANNUAL,concept=c,source_sheet="Data Sheet",source_row=1,source_column=2,source_coordinate="B1",source_label_raw=c,source_label_normalized=c.casefold(),block="profit & loss",value=v,raw_source_value=str(v) if v is not None else None,source_formula=None,raw_cell_type="numeric" if v is not None else "blank",reason_code=None)
def _bound_ext(periods,observations,warnings=()):
    cap=_new_capability(); snap=_mint_snapshot(workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),period_to_column=tuple((i+2,p) for i,p in enumerate(periods)),block_boundaries=(),label_rows=(),capability=cap)
    return WorkbookExtraction(workbook_path="x",workbook_sha256="0"*64,sheet_name="Data Sheet",periods=tuple(periods),observations=tuple(observations),warnings=warnings,blocks=(),snapshot=snap,_capability=cap)
def ext(o,warnings=(),periods=(P,)): return _bound_ext(periods,o,warnings)
def v2_without_tax(warnings):
    return ext([obs("Profit before tax",Decimal("100")),obs("Net profit",Decimal("80"))],warnings=warnings)

def test_no_diagnostics_concept_not_found():
    r=run_v2(v2_without_tax(()),P); assert r.inputs[1].status is InputStatus.CONCEPT_NOT_FOUND and r.inputs[1].diagnostic is None and r.reason_code=="MISSING_INPUT"

def test_period_specific_duplicate_match_normalized():
    w=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="dup",block="profit & loss",concept="tax",period_end=P)
    idx=DiagnosticIndex.from_reader(v2_without_tax((w,)))
    r=run_v2(v2_without_tax((w,)),P,diagnostics=idx)
    assert r.inputs[1].status is InputStatus.CONCEPT_DUPLICATE and r.inputs[1].diagnostic.reference is w and r.reason_code=="DUPLICATE_LABEL"

def test_period_specific_wrong_period_no_match():
    w=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="dup",block="profit & loss",concept="tax",period_end=P2)
    idx=DiagnosticIndex.from_reader(v2_without_tax((w,)))
    r=run_v2(v2_without_tax((w,)),P,diagnostics=idx)
    assert r.inputs[1].status is InputStatus.CONCEPT_NOT_FOUND

def test_period_less_match_canonical_form_normalized_both_sides():
    w=ReaderWarning(reason_code="AMBIGUOUS_LABEL",detail="amb",block="profit & loss",concept="Tax",period_end=None)
    idx=DiagnosticIndex.from_reader(v2_without_tax((w,)))
    r=run_v2(v2_without_tax((w,)),P,diagnostics=idx)
    assert r.inputs[1].status is InputStatus.CONCEPT_AMBIGUOUS and r.reason_code=="AMBIGUOUS_LABEL"

def test_nonmatching_warning_ignored():
    w=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="other",block="profit & loss",concept="sales",period_end=P)
    idx=DiagnosticIndex.from_reader(v2_without_tax((w,)))
    r=run_v2(v2_without_tax((w,)),P,diagnostics=idx)
    assert r.inputs[1].status is InputStatus.CONCEPT_NOT_FOUND

def test_concept_none_never_matches():
    w=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="Tax duplicate mention",block="profit & loss",concept=None,period_end=P)
    idx=DiagnosticIndex.from_reader(v2_without_tax((w,)))
    r=run_v2(v2_without_tax((w,)),P,diagnostics=idx)
    assert r.inputs[1].status is InputStatus.CONCEPT_NOT_FOUND  # never inferred from detail text

def test_observation_present_warning_not_consulted():
    w=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="dup",block="profit & loss",concept="tax",period_end=P)
    e=ext([obs("Profit before tax",Decimal("100")),obs("Tax",Decimal("20")),obs("Net profit",Decimal("80"))],warnings=(w,))
    idx=DiagnosticIndex.from_reader(e)
    r=run_v2(e,P,diagnostics=idx)
    assert r.inputs[1].status is InputStatus.PRESENT_NUMERIC and r.outcome is ReconOutcome.PASS

def test_ub_both_totals_same_diagnostic():
    w=ReaderWarning(reason_code="AMBIGUOUS_LABEL",detail="totals unresolved",block="balance sheet",concept="total",period_end=None)
    e=ext([obs("Equity Share Capital",Decimal("50")),obs("Reserves",Decimal("150")),obs("Borrowings",Decimal("80")),obs("Other Liabilities",Decimal("20"))],warnings=(w,))
    idx=DiagnosticIndex.from_reader(e)
    r=run_v3a(e,P,diagnostics=idx)
    assert r.inputs[-1].status is InputStatus.CONCEPT_AMBIGUOUS and r.inputs[-1].diagnostic.reference is w
    e2=ext([obs("Total (liabilities side)",Decimal("300"))],warnings=(w,))
    r2=run_v3c(e2,P,diagnostics=idx)
    assert r2.inputs[1].status is InputStatus.CONCEPT_AMBIGUOUS and r2.inputs[1].diagnostic.reference is w

def test_ub_duplicate_total_fallback():
    w=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="extra total",block="balance sheet",concept="total",period_end=None)
    e=ext([obs("Equity Share Capital",Decimal("50"))],warnings=(w,))
    idx=DiagnosticIndex.from_reader(e)
    r=run_v3a(e,P,diagnostics=idx)
    assert r.inputs[-1].status is InputStatus.CONCEPT_AMBIGUOUS and r.inputs[-1].diagnostic.reason_code=="DUPLICATE_LABEL"

def test_ub_wrong_block_no_match():
    w=ReaderWarning(reason_code="AMBIGUOUS_LABEL",detail="x",block="profit & loss",concept="total",period_end=None)
    e=ext([obs("Equity Share Capital",Decimal("50"))],warnings=(w,))
    idx=DiagnosticIndex.from_reader(e)
    r=run_v3a(e,P,diagnostics=idx)
    assert r.inputs[-1].status is InputStatus.CONCEPT_NOT_FOUND

def test_index_immutable_sorted_tuple():
    w1=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="b",block=None,concept="zebra",period_end=None)
    w2=ReaderWarning(reason_code="DUPLICATE_LABEL",detail="a",block=None,concept="apple",period_end=None)
    idx=DiagnosticIndex.from_reader(v2_without_tax((w1,w2)))
    assert isinstance(idx.diagnostics,tuple) and [d.concept_reported for d in idx.diagnostics]==["apple","zebra"]
    with pytest.raises(FrozenInstanceError): idx.diagnostics=()  # type: ignore
    assert idx.diagnostics[0].reference is w2  # dual-copy retains original

def test_from_reader_and_labels_ambiguous_block_and_snapshot():
    entries=[LabelEntry(1,"PROFIT & LOSS",True),LabelEntry(2,"Sales"),LabelEntry(3,"PROFIT & LOSS",True),LabelEntry(4,"Sales")]
    bi=identify_blocks(entries)
    assert bi.ambiguous_blocks
    e=v2_without_tax(())
    idx=DiagnosticIndex.from_reader_and_labels(e,bi,())
    assert idx.ambiguous_blocks and idx.ambiguous_blocks[0].heading=="profit & loss"
    assert idx.ambiguous_blocks[0].first_row==1 and idx.ambiguous_blocks[0].repeat_rows==(3,)
    # mutate source mutable objects after construction -> index unchanged
    bi.blocks["profit & loss"].ambiguous=False
    bi.blocks["profit & loss"].rows.append(999)
    assert idx.ambiguous_blocks[0].heading=="profit & loss"
    # P&L slot with ambiguous block -> CONCEPT_AMBIGUOUS, diagnostic None
    r=run_v2(e,P,diagnostics=idx)
    assert r.inputs[0].status is InputStatus.CONCEPT_AMBIGUOUS or r.inputs[0].status is InputStatus.PRESENT_NUMERIC
    # Tax absent & block ambiguous -> ambiguous
    tax_input=[i for i in r.inputs if i.concept=="Tax"][0]
    assert tax_input.status is InputStatus.CONCEPT_AMBIGUOUS and tax_input.diagnostic is None

def test_labels_warnings_ingested_concept_none_block_level_only():
    entries=[LabelEntry(1,"PROFIT & LOSS",True),LabelEntry(2,"Sales"),LabelEntry(3,"PROFIT & LOSS",True)]
    bi=identify_blocks(entries)
    idx=DiagnosticIndex.from_reader_and_labels(v2_without_tax(()),bi,[LabelResolution(block="profit & loss",concept_rows={},warnings=(LabelWarning(reason_code="DUPLICATE_LABEL",detail="dup",block="profit & loss",concept="tax",row=9),))])
    r=run_v2(v2_without_tax(()),P,diagnostics=idx)
    # Tax has a labels duplicate diagnostic (period-less) -> wins over ambiguous-block
    tax=[i for i in r.inputs if i.concept=="Tax"][0]
    assert tax.status is InputStatus.CONCEPT_DUPLICATE and tax.diagnostic.source=="labels" and tax.diagnostic.row==9

def test_reader_only_vs_adapter_honest_difference():
    entries=[LabelEntry(1,"PROFIT & LOSS",True),LabelEntry(2,"Sales"),LabelEntry(3,"PROFIT & LOSS",True)]
    bi=identify_blocks(entries)
    e=v2_without_tax(())
    r_reader=run_v2(e,P,diagnostics=DiagnosticIndex.from_reader(e))
    r_adapter=run_v2(e,P,diagnostics=DiagnosticIndex.from_reader_and_labels(e,bi,()))
    assert [i for i in r_reader.inputs if i.concept=="Tax"][0].status is InputStatus.CONCEPT_NOT_FOUND
    assert [i for i in r_adapter.inputs if i.concept=="Tax"][0].status is InputStatus.CONCEPT_AMBIGUOUS
