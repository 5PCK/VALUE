"""R-5 tests: shared Operating Profit helper (§6.C) + V1 parity.

Helper contract: exactly eight canonical components in order/sign,
None=missing (never omitted / zero-filled), strict validation, exact
Fraction arithmetic independent of ambient Decimal context, ordered
trace. Parity: V1 results, outcomes, reasons, ReconInput ordering and
derived_from ordering/values unchanged after the refactor, on both
synthetic fixtures and the real NALCO workbook.
"""
import pytest
from dataclasses import replace
from datetime import date
from decimal import Decimal, localcontext, getcontext
from fractions import Fraction
from pathlib import Path

from value_analyser.core.financial_derivations import (
    OPERATING_PROFIT_TERMS,
    OperatingProfitComponent,
    OperatingProfitDerivation,
    derive_operating_profit,
)
from value_analyser.importer.labels import normalize_label
from value_analyser.importer.snapshot import BlockBoundarySnapshot, LabelRowSnapshot, _mint_snapshot, _new_capability
from value_analyser.importer.workbook_reader import (
    ANNUAL, CellObservation, WorkbookExtraction, extract_annual_workbook,
)
from value_analyser.recon import run_all_reconciliations, run_v1
from value_analyser.recon.results import InputStatus, ReconOutcome

P = date(2024, 3, 31)
D = Decimal

REPO_ROOT = Path(__file__).resolve().parents[2]
REAL_WORKBOOK = REPO_ROOT / "uploads" / "Natl. Aluminium.xlsx"


def comp(concept, sign, value):
    return OperatingProfitComponent(concept, sign, value)


def full_components(**overrides):
    """FY2022-like components; OP = 4550.50 (dictionary §14.3)."""
    vals = {
        "Sales": D("14114.08"), "Raw Material Cost": D("7100.00"),
        "Change in Inventory": D("100.00"), "Power and Fuel": D("2000.00"),
        "Other Mfr. Exp": D("300.00"), "Employee Cost": D("100.00"),
        "Selling and admin": D("63.58"), "Other Expenses": D("100.00"),
    }
    vals.update(overrides)
    return tuple(comp(c, s, vals[c]) for c, s in OPERATING_PROFIT_TERMS)


# --- Helper: exact derivation ----------------------------------------------

def test_helper_exact_op_value():
    r = derive_operating_profit(full_components())
    assert r.value == D("4550.50")
    assert r.missing_concepts == ()
    assert [c.concept for c in r.components] == [c for c, _ in OPERATING_PROFIT_TERMS]
    assert [c.sign for c in r.components] == [s for _, s in OPERATING_PROFIT_TERMS]


def test_helper_change_in_inventory_sign():
    # Positive Change reduces expenses (adds to OP); negative increases them.
    pos = derive_operating_profit(full_components(**{"Change in Inventory": D("47.43")}))
    neg = derive_operating_profit(full_components(**{"Change in Inventory": D("-47.43")}))
    assert pos.value - neg.value == 2 * D("47.43")


def test_helper_exact_beyond_default_precision():
    big = D("123456789012345678901234567890.55")
    r = derive_operating_profit(full_components(Sales=big))
    # Independent oracle: hand-computed literal (big - 9563.58), NOT the
    # production _fraction_to_decimal helper (R-5 Correction B).
    assert r.value == D("123456789012345678901234558326.97")


@pytest.mark.parametrize("prec", [1, 6, 28, 50])
def test_helper_ambient_context_independence(prec):
    with localcontext() as ctx:
        ctx.prec = prec
        r = derive_operating_profit(full_components())
    assert r.value == D("4550.50")


# --- Helper: missing behaviour (each component) -----------------------------

@pytest.mark.parametrize("idx", range(8))
def test_helper_each_missing_component(idx):
    comps = list(full_components())
    c = comps[idx]
    comps[idx] = comp(c.concept, c.sign, None)
    r = derive_operating_profit(tuple(comps))
    assert r.value is None
    assert r.missing_concepts == (c.concept,)
    assert len(r.components) == 8  # never omitted


def test_helper_multiple_missing_named_in_canonical_order():
    comps = list(full_components())
    comps[7] = comp(comps[7].concept, comps[7].sign, None)
    comps[1] = comp(comps[1].concept, comps[1].sign, None)
    r = derive_operating_profit(comps)
    assert r.value is None
    assert r.missing_concepts == ("Raw Material Cost", "Other Expenses")


def test_helper_missing_is_not_zero():
    r = derive_operating_profit(full_components(Sales=None))
    assert r.value is None  # not 0, not a partial sum


# --- Helper: validation / type matrix ---------------------------------------

def test_helper_rejects_wrong_length():
    with pytest.raises(ValueError):
        derive_operating_profit(full_components()[:7])
    with pytest.raises(ValueError):
        derive_operating_profit(full_components() + (comp("Sales", 1, D("1")),))


def test_helper_rejects_wrong_order_and_duplicates():
    comps = list(full_components())
    comps[0], comps[1] = comps[1], comps[0]
    with pytest.raises(ValueError):
        derive_operating_profit(tuple(comps))
    dup = list(full_components())
    dup[1] = comp("Sales", 1, D("1.00"))
    with pytest.raises(ValueError):
        derive_operating_profit(tuple(dup))


def test_helper_rejects_unknown_concept_and_wrong_sign():
    comps = list(full_components())
    comps[0] = comp("Revenue", 1, D("1.00"))
    with pytest.raises(ValueError):
        derive_operating_profit(tuple(comps))
    comps = list(full_components())
    comps[0] = comp("Sales", -1, D("1.00"))
    with pytest.raises(ValueError):
        derive_operating_profit(tuple(comps))


def test_helper_rejects_non_component_and_bad_container():
    with pytest.raises(TypeError):
        derive_operating_profit(tuple(list(full_components())[:7] + ["Sales"]))
    with pytest.raises(TypeError):
        derive_operating_profit("Sales")
    with pytest.raises(TypeError):
        derive_operating_profit(None)


@pytest.mark.parametrize("bad", [1.5, 1, True, "10.00"])
def test_component_rejects_non_decimal_values(bad):
    with pytest.raises(TypeError):
        comp("Sales", 1, bad)


@pytest.mark.parametrize("bad", [D("NaN"), D("Infinity"), D("-Infinity")])
def test_component_rejects_nonfinite(bad):
    with pytest.raises(ValueError):
        comp("Sales", 1, bad)


def test_component_sign_validation():
    with pytest.raises(ValueError):
        comp("Sales", 0, D("1"))
    with pytest.raises(ValueError):
        comp("Sales", 2, D("1"))
    with pytest.raises(TypeError):
        comp("Sales", True, D("1"))
    with pytest.raises(TypeError):
        comp("Sales", 1.0, D("1"))


def test_component_concept_type():
    with pytest.raises(TypeError):
        comp(1, 1, D("1"))
    assert comp("Sales", 1, None).value is None


def test_derivation_trace_snapshot_and_immutability():
    comps = list(full_components())
    r = derive_operating_profit(comps)
    comps.append(comp("Sales", 1, D("9")))
    assert len(r.components) == 8 and isinstance(r.components, tuple)
    with pytest.raises(Exception):
        r.value = D("0")  # frozen


def test_derivation_object_validation():
    good = full_components()
    with pytest.raises(TypeError):
        OperatingProfitDerivation(D("1"), ("x",) * 8, ())
    with pytest.raises(TypeError):
        OperatingProfitDerivation(1.5, good, ())
    with pytest.raises(ValueError):
        OperatingProfitDerivation(D("NaN"), good, ())
    with pytest.raises(TypeError):
        OperatingProfitDerivation(None, good, "Sales")


def test_derivation_constructor_invariants():  # R-5 Correction A
    good = full_components()
    # Consistent constructions still accepted (incl. list snapshot).
    OperatingProfitDerivation(D("4550.50"), good, ())
    OperatingProfitDerivation(D("4550.50"), list(good), [])
    missing_comps = list(good)
    missing_comps[2] = comp("Change in Inventory", 1, None)
    OperatingProfitDerivation(None, tuple(missing_comps), ("Change in Inventory",))
    # Wrong length.
    with pytest.raises(ValueError):
        OperatingProfitDerivation(D("1"), good[:7], ())
    with pytest.raises(ValueError):
        OperatingProfitDerivation(None, good + (good[0],), ())
    # Wrong canonical order / unknown concept / wrong sign.
    swapped = list(good); swapped[0], swapped[1] = swapped[1], swapped[0]
    with pytest.raises(ValueError):
        OperatingProfitDerivation(D("1"), tuple(swapped), ())
    unknown = list(good); unknown[0] = comp("Revenue", 1, D("1"))
    with pytest.raises(ValueError):
        OperatingProfitDerivation(D("1"), tuple(unknown), ())
    wrong_sign = list(good); wrong_sign[0] = comp("Sales", -1, D("1"))
    with pytest.raises(ValueError):
        OperatingProfitDerivation(D("1"), tuple(wrong_sign), ())
    # missing_concepts inconsistent with component None values.
    with pytest.raises(ValueError):  # claims missing, none are
        OperatingProfitDerivation(None, good, ("Sales",))
    with pytest.raises(ValueError):  # a component is None, not named
        OperatingProfitDerivation(None, tuple(missing_comps), ())
    with pytest.raises(ValueError):  # wrong concept named
        OperatingProfitDerivation(None, tuple(missing_comps), ("Sales",))
    with pytest.raises(ValueError):  # right concept, wrong order (two missing)
        two = list(good); two[7] = comp("Other Expenses", -1, None); two[1] = comp("Raw Material Cost", -1, None)
        OperatingProfitDerivation(None, tuple(two), ("Other Expenses", "Raw Material Cost"))
    # value/missing inconsistency.
    with pytest.raises(ValueError):  # value present but missing named
        OperatingProfitDerivation(D("1"), tuple(missing_comps), ("Change in Inventory",))
    with pytest.raises(ValueError):  # value None but nothing missing
        OperatingProfitDerivation(None, good, ())


# --- V1 parity (synthetic) ---------------------------------------------------

def obs(concept, value, raw="numeric", reason=None):
    return CellObservation(period_end=P, period_concept=ANNUAL, concept=concept,
        source_sheet="Data Sheet", source_row=1, source_column=2, source_coordinate="B1",
        source_label_raw=concept, source_label_normalized=concept.casefold(),
        block="profit & loss", value=value,
        raw_source_value=str(value) if value is not None else None,
        source_formula=None, raw_cell_type=raw, reason_code=reason)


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


def ext(observations):
    return _bound_ext((P,), observations)


def make_v1(op_target="100.00", other="10.00", dep="5.00", intr="3.00", pbt=None, drop=(), typ=None):
    sales = D(op_target) + D("100")
    pairs = [("Sales", sales), ("Raw Material Cost", D("100")), ("Change in Inventory", D("10")),
             ("Power and Fuel", D("5")), ("Other Mfr. Exp", D("5")), ("Employee Cost", D("0")),
             ("Selling and admin", D("0")), ("Other Expenses", D("0"))]
    obslist = []
    for name, val in pairs:
        if name in drop:
            continue
        if name == typ:
            obslist.append(obs(name, None, raw="text", reason="NON_NUMERIC_VALUE"))
        else:
            obslist.append(obs(name, val))
    pbt_val = D(pbt) if pbt is not None else D(op_target) + D(other) - D(dep) - D(intr)
    obslist += [obs("Other Income", D(other)), obs("Depreciation", D(dep)),
                obs("Interest", D(intr)), obs("Profit before tax", pbt_val)]
    return ext(obslist)


def test_v1_parity_pass_ordering_and_derived_from():
    r = run_v1(make_v1(), P)
    assert r.outcome is ReconOutcome.PASS and r.diff == D("0") and r.reason_code is None
    assert r.k == 12 and r.bound == D("0.06") and r.u == D("0.01")
    assert [i.concept for i in r.inputs] == ["Operating Profit", "Other Income",
        "Depreciation", "Interest", "Profit before tax"]
    op = r.inputs[0]
    assert op.role == "derived_operating_profit" and op.sign == 1 and op.observation is None
    assert op.status is InputStatus.PRESENT_NUMERIC
    assert [(c.concept, c.sign) for c in op.derived_from] == list(OPERATING_PROFIT_TERMS)
    assert all(c.status is InputStatus.PRESENT_NUMERIC for c in op.derived_from)


@pytest.mark.parametrize("pbt,exp_outcome,exp_diff", [
    ("101.94", ReconOutcome.ROUNDING, D("0.06")),
    ("101.93", ReconOutcome.MISMATCH, D("0.07")),
    ("102.05", ReconOutcome.ROUNDING, D("-0.05")),
])
def test_v1_parity_outcomes_reasons_diffs(pbt, exp_outcome, exp_diff):
    r = run_v1(make_v1(pbt=pbt), P)
    assert r.outcome is exp_outcome and r.diff == exp_diff
    assert r.reason_code == ("RECONCILIATION_ROUNDING" if exp_outcome is ReconOutcome.ROUNDING
                             else "RECONCILIATION_MISMATCH")


def test_v1_parity_missing_component_status_and_reason():
    r = run_v1(make_v1(drop=("Employee Cost",)), P)
    op = r.inputs[0]
    assert r.outcome is ReconOutcome.NOT_EVALUABLE and r.diff is None
    assert op.status is InputStatus.CONCEPT_NOT_FOUND
    assert len(op.derived_from) == 8
    assert r.reason_code == "MISSING_INPUT"


def test_v1_parity_type_error_component():
    r = run_v1(make_v1(typ="Power and Fuel"), P)
    op = r.inputs[0]
    assert r.outcome is ReconOutcome.NOT_EVALUABLE
    assert op.status is InputStatus.PRESENT_TYPE_ERROR
    assert r.reason_code == "NON_NUMERIC_VALUE"


def test_v1_parity_first_failing_status_wins():
    # Drop Sales (first term, CONCEPT_NOT_FOUND) and make Power a TYPE_ERROR:
    # OP status must be first non-numeric in term order (pre-refactor rule).
    r = run_v1(make_v1(drop=("Sales",), typ="Power and Fuel"), P)
    assert r.inputs[0].status is InputStatus.CONCEPT_NOT_FOUND


def test_v1_parity_change_in_inventory_numeric_effect():
    e = make_v1()
    # Replace Change in Inventory 10 -> -47.43: OP falls by 57.43 -> MISMATCH.
    obslist = [obs(o.concept, D("-47.43")) if o.concept == "Change in Inventory" else o
               for o in e.observations]
    r = run_v1(ext(obslist), P)
    assert r.diff == D("-57.43") and r.outcome is ReconOutcome.MISMATCH


def test_v1_parity_helper_agrees_with_derived_from():
    r = run_v1(make_v1(), P)
    op = r.inputs[0]
    comps = tuple(OperatingProfitComponent(
        c.concept, c.sign, c.observation.value if c.status is InputStatus.PRESENT_NUMERIC else None)
        for c in op.derived_from)
    d = derive_operating_profit(comps)
    assert d.value == D("100.00")  # EBIT-basis OP target of the fixture


# --- V1 parity (real workbook) ------------------------------------------------

@pytest.mark.skipif(not REAL_WORKBOOK.exists(), reason="reference workbook not present")
def test_v1_parity_real_workbook():
    e = extract_annual_workbook(REAL_WORKBOOK)
    results = run_all_reconciliations(e)
    assert len(results) == 80
    assert len({x.period_end for x in results}) == 10
    v1s = [x for x in results if getattr(x, "check_id", None) == "V1"]
    assert len(v1s) == 10
    assert all(x.outcome is ReconOutcome.PASS and x.diff == D("0") and x.reason_code is None for x in v1s)
    for x in v1s:
        assert [i.concept for i in x.inputs] == ["Operating Profit", "Other Income",
            "Depreciation", "Interest", "Profit before tax"]
        op = x.inputs[0]
        assert [(c.concept, c.sign) for c in op.derived_from] == list(OPERATING_PROFIT_TERMS)
        assert all(c.status is InputStatus.PRESENT_NUMERIC for c in op.derived_from)
        # Independent Decimal oracle for the derived OP (sum of signed Decimals).
        oracle = sum((D(c.sign) * c.observation.value for c in op.derived_from), D("0"))
        helper = derive_operating_profit(tuple(
            OperatingProfitComponent(c.concept, c.sign, c.observation.value) for c in op.derived_from))
        assert helper.value == oracle
    # V5 residues unchanged (rounding, dataset-level).
    v5 = sorted({(str(x.period_end), str(x.diff)) for x in results if getattr(x, "check_id", None) == "V5"})
    assert v5[0][1] == "44420" and ("2019-03-31", "-12510") in v5 and ("2026-03-31", "-41065") in v5
    non_v5_bad = [x for x in results if getattr(x, "check_id", "V3") != "V5" and x.outcome is not ReconOutcome.PASS]
    assert non_v5_bad == []
