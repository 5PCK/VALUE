"""V2 PBT-Tax identity (Task 5)."""
from value_analyser.importer.workbook_reader import WorkbookExtraction
from .engine import CHECKS, Slot, build_inputs, evaluate, signed_diff, validate_extraction
from .results import ReconciliationResult

_SLOTS = (Slot("Profit before tax", "profit_before_tax", 1), Slot("Tax", "tax", -1), Slot("Net profit", "net_profit", -1))

def run_v2(extraction: WorkbookExtraction, period_end, diagnostics=None) -> ReconciliationResult:
    validate_extraction(extraction, period_end)
    inputs = build_inputs(_SLOTS, extraction, period_end, diagnostics)
    return evaluate(CHECKS["V2"], period_end, inputs, signed_diff(inputs))
