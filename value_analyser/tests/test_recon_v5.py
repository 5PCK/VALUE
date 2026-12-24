import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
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
