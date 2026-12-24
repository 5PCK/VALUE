"""V1 Operating-Profit identity (Task 5, derived OP per dictionary §6.C)."""

from fractions import Fraction

from value_analyser.importer.workbook_reader import WorkbookExtraction

from .engine import CHECKS, Slot, build_input, build_inputs, evaluate, numeric_fraction, validate_extraction
from .results import InputStatus, ReconInput, ReconciliationResult

# OP = Sales - (RawMat - ChangeInv + Power + OtherMfr + Employee + SellingAdmin + OtherExpenses)
_OP_TERMS = (
    ("Sales", 1),
    ("Raw Material Cost", -1),
    ("Change in Inventory", 1),
    ("Power and Fuel", -1),
    ("Other Mfr. Exp", -1),
    ("Employee Cost", -1),
    ("Selling and admin", -1),
    ("Other Expenses", -1),
)


def run_v1(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    spec = CHECKS["V1"]
    comps = tuple(
        build_input(concept, f"operating_profit_component", sign, extraction, period_end, diagnostics)
        for concept, sign in _OP_TERMS
    )
    all_numeric = all(c.status is InputStatus.PRESENT_NUMERIC for c in comps)
    if all_numeric:
        op_value = sum((c.sign * numeric_fraction(c) for c in comps), Fraction(0))
        status = InputStatus.PRESENT_NUMERIC
    else:
        op_value = None
        status = next(c.status for c in comps if c.status is not InputStatus.PRESENT_NUMERIC)
    op_input = ReconInput(
        concept="Operating Profit", role="derived_operating_profit", sign=1,
        observation=None, status=status, diagnostic=None, derived_from=comps,
    )
    rest_slots = (
        Slot("Other Income", "other_income", 1),
        Slot("Depreciation", "depreciation", -1),
        Slot("Interest", "interest", -1),
        Slot("Profit before tax", "profit_before_tax", -1),
    )
    rest = build_inputs(rest_slots, extraction, period_end, diagnostics)
    inputs = (op_input,) + rest
    diff = None
    if op_value is not None and all(i.status is InputStatus.PRESENT_NUMERIC for i in rest):
        diff = op_value
        for i in rest:
            diff += i.sign * numeric_fraction(i)
    return evaluate(spec, period_end, inputs, diff)
