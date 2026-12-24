"""V4 cash-flow identity (Task 5)."""
from value_analyser.importer.workbook_reader import WorkbookExtraction
from .engine import CHECKS, Slot, build_inputs, evaluate, signed_diff, validate_extraction
from .results import ReconciliationResult

_SLOTS = (Slot("Cash from Operating Activity", "cash_from_operating_activity", 1),
          Slot("Cash from Investing Activity", "cash_from_investing_activity", 1),
          Slot("Cash from Financing Activity", "cash_from_financing_activity", 1),
          Slot("Net Cash Flow", "net_cash_flow", -1))

def run_v4(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    inputs = build_inputs(_SLOTS, extraction, period_end, diagnostics)
    return evaluate(CHECKS["V4"], period_end, inputs, signed_diff(inputs))
