import pytest
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v5
from value_analyser.recon.results import InputStatus, ReconOutcome

P = date(2024, 3, 31)

def obs(concept, value, period=P, raw="numeric", reason=None):
    return CellObservation(period_end=period, period_concept=ANNUAL, concept=concept, source_sheet="Data Sheet",
        source_row=1, source_column=2, source_coordinate="B1", source_label_raw=concept,
        source_label_normalized=concept.casefold(), block="balance sheet", value=value,
        raw_source_value=str(value) if value is not None else None, source_formula=None,
        raw_cell_type=raw, reason_code=reason)

def _bound_ext(periods, observations, warnings=()):
    cap = _new_capability()
    snap = _mint_snapshot(workbook_sha256="0" * 64, sheet_name="Data Sheet",
        periods=tuple(periods),
        period_to_column=tuple((i + 2, p) for i, p in enumerate(periods)),
        block_boundaries=(), label_rows=(), capability=cap)
    return WorkbookExtraction(workbook_path="x", workbook_sha256="0" * 64, sheet_name="Data Sheet",
        periods=tuple(periods), observations=tuple(observations), warnings=warnings,
        blocks=(), snapshot=snap, _capability=cap)

def ext(observations, periods=(P,), warnings=()):
    return _bound_ext(periods, observations, warnings)

def base(shares="10000000", face="5", capital="5.00"):
    return ext([obs("No. of Equity Shares", Decimal(shares)), obs("Face value", Decimal(face)),
                obs("Equity Share Capital", Decimal(capital))])

def test_v5_pass_zero():
    r = run_v5(base(), P)
    assert r.outcome is ReconOutcome.PASS and r.diff == Decimal("0") and r.bound == Decimal("50000")
    assert r.k == 1 and r.u == Decimal("100000") and r.unit == "INR" and r.reason_code is None
    assert len(r.inputs) == 3 and all(i.status is InputStatus.PRESENT_NUMERIC for i in r.inputs)

def test_v5_rounding_at_bound_inclusive():
    # residue 50000: capital 4.995 -> shares*face 50,000,000 - 49,950,000 = 50000
    r = run_v5(base(capital="4.995"), P)
    assert r.outcome is ReconOutcome.ROUNDING and r.diff == Decimal("50000") and r.reason_code == "RECONCILIATION_ROUNDING"

def test_v5_residue_44420_rounding():
    r = run_v5(base(capital="4.995558"), P)  # 50,000,000-49,955,580=44420
    assert r.outcome is ReconOutcome.ROUNDING and abs(r.diff) == Decimal("44420")

def test_v5_mismatch_at_50005():
    r = run_v5(base(capital="4.9949995"), P)
    assert r.outcome is ReconOutcome.MISMATCH and r.diff == Decimal("50005") and r.reason_code == "RECONCILIATION_MISMATCH"

def test_v5_negative_rounding():
    r = run_v5(base(capital="5.0005"), P)
    assert r.outcome is ReconOutcome.ROUNDING and r.diff == Decimal("-5000")

def test_v5_missing_blank_not_zero():
    e = ext([obs("No. of Equity Shares", None, raw="blank"), obs("Face value", Decimal("5")), obs("Equity Share Capital", Decimal("5"))])
    r = run_v5(e, P)
    assert r.outcome is ReconOutcome.NOT_EVALUABLE and r.diff is None and r.bound is None
    assert r.inputs[0].status is InputStatus.PRESENT_MISSING and r.inputs[0].observation.raw_cell_type == "blank"
    assert r.reason_code == "MISSING_INPUT"

def test_v5_formula_no_cache_same_status():
    e = ext([obs("No. of Equity Shares", None, raw="formula-no-cache", reason="FORMULA_WITHOUT_CACHED_VALUE"),
             obs("Face value", Decimal("5")), obs("Equity Share Capital", Decimal("5"))])
    r = run_v5(e, P)
    assert r.inputs[0].status is InputStatus.PRESENT_MISSING
    assert r.reason_code == "FORMULA_WITHOUT_CACHED_VALUE"

def test_v5_type_error():
    e = ext([obs("No. of Equity Shares", None, raw="text", reason="NON_NUMERIC_VALUE"),
             obs("Face value", Decimal("5")), obs("Equity Share Capital", Decimal("5"))])
    r = run_v5(e, P)
    assert r.inputs[0].status is InputStatus.PRESENT_TYPE_ERROR and r.reason_code == "NON_NUMERIC_VALUE"
    assert r.outcome is ReconOutcome.NOT_EVALUABLE

def test_v5_absent_concept_not_evaluable():
    e = ext([obs("Face value", Decimal("5")), obs("Equity Share Capital", Decimal("5"))])
    r = run_v5(e, P)
    assert r.inputs[0].status is InputStatus.CONCEPT_NOT_FOUND and r.inputs[0].observation is None
    assert r.reason_code == "MISSING_INPUT"

def test_v5_unknown_period_raises():
    with pytest.raises(ValueError):
        run_v5(base(), date(2025, 3, 31))

def test_v5_duplicate_key_raises():
    e = base(); e2 = ext(list(e.observations) + [obs("Face value", Decimal("5"))])
    with pytest.raises(ValueError):
        run_v5(e2, P)
