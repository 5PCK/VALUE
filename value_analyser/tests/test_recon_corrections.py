"""Task 5 correction-pass tests: validation, immutability, severity, V1/UB effects."""
import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, ReaderWarning, WorkbookExtraction
from value_analyser.recon import DiagnosticIndex, ReconciliationResult, ReconOutcome, run_v1, run_v3
from value_analyser.recon.results import AmbiguousBlockFact, InputStatus, ReconInput, SEVERITY_RANK, SourceDiagnostic, V3Aggregate, _worst
from value_analyser.recon.v3 import run_v3a, run_v3b

P = date(2024, 3, 31)

def obs(c, v, period=P, block="profit & loss", raw="numeric", reason=None):
    return CellObservation(period_end=period, period_concept=ANNUAL, concept=c, source_sheet="Data Sheet",
        source_row=1, source_column=2, source_coordinate="B1", source_label_raw=c,
        source_label_normalized=c.casefold(), block=block, value=v,
        raw_source_value=str(v) if v is not None else None, source_formula=None,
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

def ext(o, warnings=(), periods=(P,)):
    return _bound_ext(periods, o, warnings)

def result(**kw):
    base = dict(check_id="V2", period_end=P, period_concept="annual", outcome=ReconOutcome.PASS,
                reason_code=None, diff=Decimal("0"), bound=Decimal("0.015"), k=3, u=Decimal("0.01"),
                unit="INR_CRORE", inputs=())
    base.update(kw)
    return ReconciliationResult(**base)

# --- C2: full severity ordering ---
def test_severity_rank_full_order():
    assert SEVERITY_RANK == {ReconOutcome.PASS: 0, ReconOutcome.ROUNDING: 1,
                             ReconOutcome.NOT_EVALUABLE: 2, ReconOutcome.MISMATCH: 3}
    assert _worst((ReconOutcome.PASS, ReconOutcome.ROUNDING)) is ReconOutcome.ROUNDING
    assert _worst((ReconOutcome.ROUNDING, ReconOutcome.NOT_EVALUABLE)) is ReconOutcome.NOT_EVALUABLE
    assert _worst((ReconOutcome.NOT_EVALUABLE, ReconOutcome.MISMATCH)) is ReconOutcome.MISMATCH
    assert _worst((ReconOutcome.PASS,)) is ReconOutcome.PASS
    assert _worst(()) is ReconOutcome.PASS

# --- C4: V3Aggregate rejects invalid component types ---
def test_v3aggregate_rejects_non_results():
    good = result(check_id="V3a")
    with pytest.raises(TypeError):
        V3Aggregate(period_end=P, period_concept="annual", outcome=ReconOutcome.PASS,
                    components=(good, "V3b", good))
    with pytest.raises(TypeError):
        V3Aggregate(period_end=P, period_concept="annual", outcome=ReconOutcome.PASS,
                    components=(good, None, good))

def test_v3aggregate_normalizes_list_to_tuple():
    a = result(check_id="V3a"); b = result(check_id="V3b"); c = result(check_id="V3c")
    agg = V3Aggregate(period_end=P, period_concept="annual", outcome=ReconOutcome.PASS, components=[a, b, c])
    assert isinstance(agg.components, tuple) and agg.components[0] is a

# --- C5: nested immutability ---
def test_inputs_list_normalized_and_not_retained_by_reference():
    inp_list = []
    r = result(inputs=inp_list)
    inp_list.append("mutation")
    assert r.inputs == ()

def test_reconinput_derived_from_normalized():
    src = [ReconInput("Sales", "r", 1, None, InputStatus.CONCEPT_NOT_FOUND)]
    ri = ReconInput("Operating Profit", "derived", 1, None, InputStatus.CONCEPT_NOT_FOUND, derived_from=src)
    src.append(ReconInput("Tax", "r", 1, None, InputStatus.CONCEPT_NOT_FOUND))
    assert isinstance(ri.derived_from, tuple) and len(ri.derived_from) == 1

def test_reconinput_rejects_bad_types():
    with pytest.raises(TypeError):
        ReconInput("Sales", "r", 1, "not-observation", InputStatus.PRESENT_NUMERIC)
    with pytest.raises(TypeError):
        ReconInput("Sales", "r", 1, None, InputStatus.CONCEPT_NOT_FOUND, diagnostic="x")
    with pytest.raises(TypeError):
        ReconInput("Sales", "r", 1, None, InputStatus.CONCEPT_NOT_FOUND, derived_from=("x",))
    with pytest.raises(ValueError):
        ReconInput("Sales", "r", True, None, InputStatus.CONCEPT_NOT_FOUND)

def test_diagnostic_index_normalizes_and_rejects():
    w = ReaderWarning(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", period_end=P)
    d = SourceDiagnostic(reason_code="DUPLICATE_LABEL", source="reader", detail="d", block="profit & loss",
                         concept_reported="tax", period_end=P, row=None, reference=w)
    lst = [d]
    idx = DiagnosticIndex(diagnostics=lst, ambiguous_blocks=[AmbiguousBlockFact("profit & loss", 1, [3])])
    lst.append(d)
    assert len(idx.diagnostics) == 1 and isinstance(idx.ambiguous_blocks[0].repeat_rows, tuple)
    with pytest.raises(TypeError):
        DiagnosticIndex(diagnostics=("not-a-diagnostic",))
    with pytest.raises(TypeError):
        SourceDiagnostic(reason_code="X", source="reader", detail="d", block=None, concept_reported=None,
                         period_end=None, row=None, reference=object())
    with pytest.raises(ValueError):
        SourceDiagnostic(reason_code="X", source="bogus", detail="d", block=None, concept_reported=None,
                         period_end=None, row=None, reference=w)

# --- C6: invalid ReconciliationResult combinations ---
def test_result_validation_matrix():
    result()  # valid PASS
    with pytest.raises(ValueError):
        result(outcome=ReconOutcome.PASS, diff=Decimal("0.01"))           # PASS nonzero
    with pytest.raises(ValueError):
        result(outcome=ReconOutcome.ROUNDING, diff=Decimal("0"))          # ROUNDING zero
    with pytest.raises(ValueError):
        result(outcome=ReconOutcome.ROUNDING, diff=Decimal("0.02"))       # ROUNDING > bound
    with pytest.raises(ValueError):
        result(outcome=ReconOutcome.MISMATCH, diff=Decimal("0.01"))       # MISMATCH <= bound
    with pytest.raises(ValueError):
        result(outcome=ReconOutcome.NOT_EVALUABLE, diff=Decimal("0"), bound=None)
    with pytest.raises(ValueError):
        result(k=0); 
    with pytest.raises(ValueError):
        result(k=True)
    with pytest.raises(ValueError):
        result(u=Decimal("0"))
    with pytest.raises(ValueError):
        result(u=Decimal("-0.01"))
    with pytest.raises(TypeError):
        result(diff=0.0)
    with pytest.raises(TypeError):
        result(u="0.01")
    with pytest.raises(ValueError):
        result(diff=Decimal("Infinity"), outcome=ReconOutcome.MISMATCH)
    # valid variants
    result(outcome=ReconOutcome.ROUNDING, diff=Decimal("0.01"), reason_code="RECONCILIATION_ROUNDING")
    result(outcome=ReconOutcome.MISMATCH, diff=Decimal("1.00"), reason_code="RECONCILIATION_MISMATCH")
    result(outcome=ReconOutcome.NOT_EVALUABLE, diff=None, bound=None, reason_code="MISSING_INPUT")

# --- C7: V1 Change in Inventory numerical effect ---
def _v1_ext(change):
    obslist = [obs("Sales", Decimal("200")), obs("Raw Material Cost", Decimal("100")),
               obs("Change in Inventory", Decimal(change)), obs("Power and Fuel", Decimal("5")),
               obs("Other Mfr. Exp", Decimal("5")), obs("Employee Cost", Decimal("0")),
               obs("Selling and admin", Decimal("0")), obs("Other Expenses", Decimal("0")),
               obs("Other Income", Decimal("10")), obs("Depreciation", Decimal("5")),
               obs("Interest", Decimal("3"))]
    # PBT fixed at 102: OP = 200-(100-change+5+5)=90+change; diff = OP+10-5-3-102 = change-10
    obslist.append(obs("Profit before tax", Decimal("102")))
    return ext(obslist)

def test_v1_change_in_inventory_numerical():
    # change=+10 -> OP=100 -> diff 0 PASS
    assert run_v1(_v1_ext("10"), P).outcome is ReconOutcome.PASS
    # change=-47.43 -> OP=42.57 -> diff=-57.43 MISMATCH (numeric effect, not just sign)
    r = run_v1(_v1_ext("-47.43"), P)
    assert r.diff == Decimal("-57.43") and r.outcome is ReconOutcome.MISMATCH
    # delta of exactly +0.06 in Change moves diff by +0.06 (0 -> ROUNDING at bound)
    r2 = run_v1(_v1_ext("10.06"), P)
    assert r2.diff == Decimal("0.06") and r2.outcome is ReconOutcome.ROUNDING

# --- C8: U-B unresolved Total affects BOTH V3a and V3b ---
def test_ub_unresolved_total_affects_v3a_and_v3b():
    w = ReaderWarning(reason_code="AMBIGUOUS_LABEL", detail="totals unresolved", block="balance sheet",
                      concept="total", period_end=None)
    e = ext([obs("Equity Share Capital", Decimal("50"), block="balance sheet"),
             obs("Reserves", Decimal("150"), block="balance sheet"),
             obs("Borrowings", Decimal("80"), block="balance sheet"),
             obs("Other Liabilities", Decimal("20"), block="balance sheet"),
             obs("Net Block", Decimal("100"), block="balance sheet"),
             obs("Capital Work in Progress", Decimal("50"), block="balance sheet"),
             obs("Investments", Decimal("50"), block="balance sheet"),
             obs("Other Assets", Decimal("100"), block="balance sheet")], warnings=(w,))
    idx = DiagnosticIndex.from_reader(e)
    ra = run_v3a(e, P, diagnostics=idx)
    rb = run_v3b(e, P, diagnostics=idx)
    assert ra.inputs[-1].concept == "Total (liabilities side)"
    assert rb.inputs[-1].concept == "Total (assets side)"
    assert ra.inputs[-1].status is InputStatus.CONCEPT_AMBIGUOUS
    assert rb.inputs[-1].status is InputStatus.CONCEPT_AMBIGUOUS
    assert ra.inputs[-1].diagnostic is rb.inputs[-1].diagnostic
    assert ra.outcome is ReconOutcome.NOT_EVALUABLE and rb.outcome is ReconOutcome.NOT_EVALUABLE
    agg = run_v3(e, P, diagnostics=idx)
    assert agg.outcome is ReconOutcome.NOT_EVALUABLE

# --- Final diagnostic validation: source/reference pairing + row type ---
from value_analyser.importer.labels import LabelWarning as _LW

def _diag(source, reference, row=None):
    return SourceDiagnostic(reason_code="DUPLICATE_LABEL", source=source, detail="d",
                            block="profit & loss", concept_reported="tax",
                            period_end=None, row=row, reference=reference)

def test_source_reader_with_reader_warning_valid():
    w = ReaderWarning(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", period_end=P)
    d = _diag("reader", w)
    assert d.reference is w and d.source == "reader"

def test_source_labels_with_label_warning_valid():
    w = _LW(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", row=9)
    d = _diag("labels", w, row=9)
    assert d.reference is w and d.source == "labels" and d.row == 9

def test_source_reader_with_label_warning_rejected():
    w = _LW(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", row=9)
    with pytest.raises(TypeError):
        _diag("reader", w)

def test_source_labels_with_reader_warning_rejected():
    w = ReaderWarning(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", period_end=P)
    with pytest.raises(TypeError):
        _diag("labels", w)

def test_boolean_row_rejected():
    w = _LW(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", row=9)
    with pytest.raises(TypeError):
        _diag("labels", w, row=True)
    with pytest.raises(TypeError):
        _diag("labels", w, row=False)

def test_integer_and_none_row_accepted():
    w = _LW(reason_code="DUPLICATE_LABEL", detail="d", block="profit & loss", concept="tax", row=9)
    assert _diag("labels", w, row=0).row == 0
    assert _diag("labels", w, row=42).row == 42
    assert _diag("labels", w, row=None).row is None
