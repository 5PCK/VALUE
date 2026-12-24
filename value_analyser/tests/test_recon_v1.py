import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.workbook_reader import ANNUAL, CellObservation, WorkbookExtraction
from value_analyser.recon import run_v1
from value_analyser.recon.results import InputStatus, ReconOutcome

P = date(2024, 3, 31)
def obs(concept, value, raw="numeric", reason=None, block="profit & loss"):
    return CellObservation(period_end=P, period_concept=ANNUAL, concept=concept, source_sheet="Data Sheet",
        source_row=1, source_column=2, source_coordinate="B1", source_label_raw=concept,
        source_label_normalized=concept.casefold(), block=block, value=value,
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

def make(op_target="100.00", other="10.00", dep="5.00", intr="3.00", pbt=None, extra=None):
    # OP = Sales - (Raw - Change + Power + Mfr + Employee + Selling + Other)
    # Choose Sales=200, Raw=100, Change=10, Power=5, Mfr=5, Emp=0, Sell=0, Other=0 -> OP=110? adjust Sales to target
    sales = Decimal(op_target) + Decimal("100")  # Raw-Change+Power+Mfr =100-10+5+5=100, OP=Sales-100=op_target
    obslist = [obs("Sales", sales), obs("Raw Material Cost", Decimal("100")), obs("Change in Inventory", Decimal("10")),
               obs("Power and Fuel", Decimal("5")), obs("Other Mfr. Exp", Decimal("5")), obs("Employee Cost", Decimal("0")),
               obs("Selling and admin", Decimal("0")), obs("Other Expenses", Decimal("0"))]
    if pbt is None:
        pbt_val = Decimal(op_target) + Decimal(other) - Decimal(dep) - Decimal(intr)
    else:
        pbt_val = Decimal(pbt)
    obslist += [obs("Other Income", Decimal(other)), obs("Depreciation", Decimal(dep)), obs("Interest", Decimal(intr)), obs("Profit before tax", pbt_val)]
    if extra: obslist += extra
    return ext(obslist)

def test_v1_pass():
    r = run_v1(make(), P)
    assert r.outcome is ReconOutcome.PASS and r.diff == Decimal("0") and r.bound == Decimal("0.06") and r.k == 12
    assert len(r.inputs) == 5
    op = r.inputs[0]
    assert op.concept == "Operating Profit" and op.observation is None and len(op.derived_from) == 8
    assert {c.concept for c in op.derived_from} == {"Sales","Raw Material Cost","Change in Inventory","Power and Fuel","Other Mfr. Exp","Employee Cost","Selling and admin","Other Expenses"}

def test_v1_rounding_at_bound():
    # pbt 0.06 low -> diff 0.06
    r = run_v1(make(pbt="101.94"), P)  # expected pbt 102.00
    assert r.outcome is ReconOutcome.ROUNDING and r.diff == Decimal("0.06")

def test_v1_mismatch_beyond_bound():
    r = run_v1(make(pbt="101.93"), P)
    assert r.outcome is ReconOutcome.MISMATCH and r.diff == Decimal("0.07")

def test_v1_negative_rounding():
    r = run_v1(make(pbt="102.05"), P)
    assert r.outcome is ReconOutcome.ROUNDING and r.diff == Decimal("-0.05")

def test_v1_derived_op_ignores_stored_operating_profit():
    e = make(extra=[obs("Operating Profit", Decimal("9999"))])
    r = run_v1(e, P)
    assert r.outcome is ReconOutcome.PASS

def test_v1_change_in_inventory_sign():
    # Change=-47.43 style: OP = Sales-(Raw - (-47.43)+...) increases expenses
    # Using make(): Change 10 contributes +10 to OP (subtracted inside). Verify via component sign
    r = run_v1(make(), P)
    comp = {c.concept: c for c in r.inputs[0].derived_from}
    assert comp["Change in Inventory"].sign == 1 and comp["Raw Material Cost"].sign == -1 and comp["Sales"].sign == 1

def test_v1_missing_component_not_evaluable_first_failing():
    e = make()
    obslist = [o for o in e.observations if o.concept != "Power and Fuel"] + [obs("Power and Fuel", None, raw="blank")]
    r = run_v1(ext(obslist), P)
    assert r.outcome is ReconOutcome.NOT_EVALUABLE and r.diff is None
    assert r.reason_code == "MISSING_INPUT"
    comp = {c.concept: c for c in r.inputs[0].derived_from}
    assert comp["Power and Fuel"].status is InputStatus.PRESENT_MISSING

def test_v1_type_error_component_preserves_reason():
    e = make()
    obslist = [o for o in e.observations if o.concept != "Sales"] + [obs("Sales", None, raw="formula-nonnumeric-cache", reason="NON_NUMERIC_VALUE")]
    r = run_v1(ext(obslist), P)
    assert r.reason_code == "NON_NUMERIC_VALUE" and r.outcome is ReconOutcome.NOT_EVALUABLE

def test_v1_absent_component_concept_not_found():
    e = make()
    obslist = [o for o in e.observations if o.concept != "Employee Cost"]
    r = run_v1(ext(obslist), P)
    comp = {c.concept: c for c in r.inputs[0].derived_from}
    assert comp["Employee Cost"].status is InputStatus.CONCEPT_NOT_FOUND and comp["Employee Cost"].observation is None
