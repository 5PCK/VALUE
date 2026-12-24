"""V1 Operating-Profit identity (Task 5, derived OP per dictionary §6.C).

The §6.C derivation itself lives in ``core.financial_derivations``
(shared with later consumers); this module keeps all V1-specific
behaviour: ReconInput construction (diagnostics, statuses), the
first-non-numeric OP status rule, and evaluation.
"""

from fractions import Fraction

from value_analyser.core.financial_derivations import OPERATING_PROFIT_TERMS, OperatingProfitComponent, derive_operating_profit
from value_analyser.importer.workbook_reader import WorkbookExtraction

from .engine import CHECKS, Slot, build_input, build_inputs, evaluate, numeric_fraction, validate_extraction
from .results import InputStatus, ReconInput, ReconciliationResult


def run_v1(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    spec = CHECKS["V1"]
    comps = tuple(
        build_input(concept, f"operating_profit_component", sign, extraction, period_end, diagnostics)
        for concept, sign in OPERATING_PROFIT_TERMS
    )
    derivation = derive_operating_profit(tuple(
        OperatingProfitComponent(
            c.concept, c.sign,
            c.observation.value if c.status is InputStatus.PRESENT_NUMERIC else None,
        )
        for c in comps
    ))
    if derivation.value is not None:
        op_value = Fraction(derivation.value)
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
